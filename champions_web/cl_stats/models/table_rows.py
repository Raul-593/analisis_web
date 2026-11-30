from typing import TypedDict


class StandingRow(TypedDict):
    team_id: int
    team_name: str
    team_crest: str | None
    played: int
    won: int
    drawn: int
    lost: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int


class MatchRow(TypedDict):
    date: str
    home: str
    away: str
    score: str
    status: str
