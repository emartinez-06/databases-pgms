import sqlalchemy as sa

from . import db
from .models import (
    AllStarAppearance,
    Appearance,
    Award,
    Batting,
    Fielding,
    HallOfFameBallot,
    Manager,
    Person,
    Pitching,
    PostseasonSeries,
    Team,
)


def _games_by_team_season(model, games):
    return (
        sa.select(
            model.playerID,
            model.teamID,
            model.yearID.label("yearID"),
            sa.func.sum(games).label("games"),
        )
        .where(games > 0)
        .group_by(model.playerID, model.teamID, model.yearID)
    )


def _player_stints():
    appearances = sa.select(
        Appearance.playerID,
        Appearance.teamID.label("teamID"),
        Appearance.yearID,
        Appearance.G_all,
        Appearance.G_dh,
    ).where(Appearance.G_all > 0)

    stats = (
        _games_by_team_season(Batting, Batting.b_G)
        .union_all(_games_by_team_season(Pitching, Pitching.p_G))
        .subquery()
    )
    has_appearance = sa.exists().where(
        Appearance.playerID == stats.c.playerID,
        Appearance.teamID == stats.c.teamID,
        Appearance.yearID == stats.c.yearID,
        Appearance.G_all > 0,
    )
    # Batting and pitching can count the same games, so use the larger total.
    missing_stints = (
        sa.select(
            stats.c.playerID,
            stats.c.teamID,
            stats.c.yearID,
            sa.func.max(stats.c.games),
            sa.literal(0),
        )
        .where(~has_appearance)
        .group_by(stats.c.playerID, stats.c.teamID, stats.c.yearID)
    )
    return appearances.union_all(missing_stints).cte("player_stints")


PLAYER_STINTS = _player_stints()


def draw_franchise_member(franchise_id):
    """Draw one eligible person uniformly, then choose a qualifying report type."""
    players = (
        sa.select(
            PLAYER_STINTS.c.playerID.label("person_id"),
            sa.literal("Player").label("role"),
        )
        .join(
            Team,
            (Team.teamID == PLAYER_STINTS.c.teamID)
            & (Team.yearID == PLAYER_STINTS.c.yearID),
        )
        .where(Team.franchID == franchise_id)
    )
    managers = (
        sa.select(Manager.playerID, sa.literal("Manager"))
        .join(Team, (Team.teamID == Manager.teamID) & (Team.yearID == Manager.yearID))
        .where(Team.franchID == franchise_id, Manager.manager_G > 0)
    )
    # Collapse repeat stints, then give each person one row in the draw.
    candidates = players.union(managers).subquery()
    role = sa.case(
        (
            sa.and_(sa.func.count() == 2, sa.func.rand() < 0.5),
            sa.literal("Player"),
        ),
        else_=sa.func.min(candidates.c.role),
    )
    return db.session.execute(
        sa.select(candidates.c.person_id, role.label("role"))
        .group_by(candidates.c.person_id)
        .order_by(sa.func.rand())
        .limit(1)
    ).first()


def list_franchise_all_stars(franchise_id):
    """Return players credited with an All-Star appearance for this franchise."""
    statement = (
        sa.select(Person)
        .join(AllStarAppearance, AllStarAppearance.playerID == Person.playerID)
        .join(
            Team,
            (Team.teamID == AllStarAppearance.teamID)
            & (Team.yearID == AllStarAppearance.yearID),
        )
        .where(Team.franchID == franchise_id, AllStarAppearance.GP > 0)
        .distinct()
        .order_by(Person.nameLast, Person.nameFirst, Person.playerID)
    )
    return db.session.scalars(statement).all()


def list_random_franchise_players(franchise_id, limit=20):
    """Sample distinct franchise players before building individual reports."""
    player_ids = (
        sa.select(PLAYER_STINTS.c.playerID)
        .join(
            Team,
            (Team.teamID == PLAYER_STINTS.c.teamID)
            & (Team.yearID == PLAYER_STINTS.c.yearID),
        )
        .where(Team.franchID == franchise_id)
        .distinct()
        .subquery()
    )
    statement = (
        sa.select(Person)
        .join(player_ids, player_ids.c.playerID == Person.playerID)
        .order_by(sa.func.rand())
        .limit(limit)
    )
    return db.session.scalars(statement).all()


def list_franchise_managers_without_playing_careers(franchise_id):
    # Check playing records across all franchises.
    played = sa.exists(
        sa.select(1)
        .select_from(PLAYER_STINTS)
        .where(PLAYER_STINTS.c.playerID == Manager.playerID)
    )
    statement = (
        sa.select(Person)
        .join(Manager, Manager.playerID == Person.playerID)
        .join(Team, (Team.teamID == Manager.teamID) & (Team.yearID == Manager.yearID))
        .where(Team.franchID == franchise_id, Manager.manager_G > 0, ~played)
        .distinct()
        .order_by(Person.nameLast, Person.nameFirst, Person.playerID)
    )
    return db.session.scalars(statement).all()


def build_player_report(player_id, franchise_id):
    """Return career and franchise statistics for a particular player."""
    statement = (
        sa.select(
            sa.func.count(sa.distinct(PLAYER_STINTS.c.yearID)),
            sa.func.sum(PLAYER_STINTS.c.G_all),
            sa.func.max(PLAYER_STINTS.c.G_dh),
        )
        .select_from(PLAYER_STINTS)
        .join(
            Team,
            (Team.teamID == PLAYER_STINTS.c.teamID)
            & (Team.yearID == PLAYER_STINTS.c.yearID),
        )
        .where(
            PLAYER_STINTS.c.playerID == player_id,
            Team.franchID == franchise_id,
        )
    )
    seasons, games, designated_hitter_games = db.session.execute(statement).one()
    if not seasons:
        return None

    positions = list(
        db.session.scalars(
            sa.select(Fielding.position)
            .join(
                Team,
                (Team.teamID == Fielding.teamID) & (Team.yearID == Fielding.yearID),
            )
            .where(
                Fielding.playerID == player_id,
                Fielding.f_G > 0,
                Team.franchID == franchise_id,
            )
            .distinct()
            .order_by(Fielding.position)
        )
    )
    # Designated hitter games are recorded in appearances rather than fielding.
    if designated_hitter_games:
        positions.append("DH")

    career_seasons = db.session.scalar(
        sa.select(sa.func.count(sa.distinct(PLAYER_STINTS.c.yearID))).where(
            PLAYER_STINTS.c.playerID == player_id
        )
    )
    awards = db.session.execute(
        sa.select(Award.yearID, Award.awardID)
        .where(Award.playerID == player_id)
        .distinct()
        .order_by(Award.yearID, Award.awardID)
    ).all()
    all_star_games = db.session.execute(
        sa.select(AllStarAppearance.yearID, sa.func.count().label("games"))
        .where(AllStarAppearance.playerID == player_id, AllStarAppearance.GP > 0)
        .group_by(AllStarAppearance.yearID)
        .order_by(AllStarAppearance.yearID)
    ).all()
    hall_of_fame = db.session.scalars(
        sa.select(HallOfFameBallot)
        .where(HallOfFameBallot.playerID == player_id)
        .order_by(HallOfFameBallot.yearID, HallOfFameBallot.votedBy)
    ).all()

    return {
        "person": db.session.get(Person, player_id),
        "person_id": player_id,
        "franchise_seasons": seasons,
        "franchise_games": games,
        "career_seasons": career_seasons,
        "positions": positions,
        "awards": awards,
        "all_star_games": all_star_games,
        "hall_of_fame": hall_of_fame,
    }


def build_manager_report(manager_id, franchise_id):
    """Return career and franchise statistics for a particular manager."""
    franchise_stints = (
        sa.select(Manager.teamID, Manager.yearID, Manager.manager_G)
        .join(Team, (Team.teamID == Manager.teamID) & (Team.yearID == Manager.yearID))
        .where(
            Manager.playerID == manager_id,
            Manager.manager_G > 0,
            Team.franchID == franchise_id,
        )
        .subquery()
    )
    seasons, games = db.session.execute(
        sa.select(
            sa.func.count(sa.distinct(franchise_stints.c.yearID)),
            sa.func.sum(franchise_stints.c.manager_G),
        )
    ).one()
    if not seasons:
        return None

    career_seasons = db.session.scalar(
        sa.select(sa.func.count(sa.distinct(Manager.yearID))).where(
            Manager.playerID == manager_id, Manager.manager_G > 0
        )
    )
    # Every manager with a qualifying stint gets credit for that team-year.
    series = db.session.scalars(
        sa.select(PostseasonSeries)
        .where(
            sa.exists().where(
                PostseasonSeries.yearID == franchise_stints.c.yearID,
                sa.or_(
                    PostseasonSeries.teamIDwinner == franchise_stints.c.teamID,
                    PostseasonSeries.teamIDloser == franchise_stints.c.teamID,
                ),
            )
        )
        .order_by(PostseasonSeries.yearID, PostseasonSeries.round)
    ).all()

    return {
        "person": db.session.get(Person, manager_id),
        "person_id": manager_id,
        "franchise_seasons": seasons,
        "franchise_games": games,
        "career_seasons": career_seasons,
        "series": series,
    }
