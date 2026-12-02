import sqlalchemy as sa

from . import db
from .models import (
    AllStarAppearance,
    Appearance,
    Award,
    Fielding,
    HallOfFameBallot,
    Manager,
    Person,
    PostseasonSeries,
    Team,
)


def build_player_report(player_id, franchise_id):
    """Return career and franchise statistics for a particular player."""
    statement = (
        sa.select(
            sa.func.count(sa.distinct(Appearance.yearID)),
            sa.func.sum(Appearance.G_all),
            sa.func.max(Appearance.G_dh),
        )
        .select_from(Appearance)
        .join(
            Team,
            (Team.teamID == Appearance.teamID) & (Team.yearID == Appearance.yearID),
        )
        .where(
            Appearance.playerID == player_id,
            Appearance.G_all > 0,
            Team.franchID == franchise_id,
        )
    )
    seasons, games, designated_hitter_games = db.session.execute(statement).one()
    if not seasons:
        return None

    positions = list(
        db.session.scalars(
            sa.select(Fielding.position)
            .join(Team, (Team.teamID == Fielding.teamID) & (Team.yearID == Fielding.yearID))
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
        sa.select(sa.func.count(sa.distinct(Appearance.yearID))).where(
            Appearance.playerID == player_id, Appearance.G_all > 0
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
