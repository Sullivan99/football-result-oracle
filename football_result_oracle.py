# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
import genlayer as gl
from genlayer.types import *
import json

class FootballResultOracle(gl.contract.Contract):
    """Verifies a football match result from a public web page using
    validator consensus over web access + LLM extraction.

    Anyone can register a match with a source URL (e.g. a BBC Sport /
    ESPN / Flashscore match page). resolve() fetches the page, asks the
    LLM to extract the final score in a strict JSON format, and stores
    the consensus result on-chain. check_prediction() then grades a
    predicted scoreline against the verified result.
    """
    matches: gl.storage.TreeMap[u256, str]
    next_id: u256

    def __init__(self):
        self.next_id = u256(0)

    @gl.public.write
    def register_match(self, home_team: str, away_team: str, source_url: str) -> u256:
        match_id = self.next_id
        record = {
            "home": home_team,
            "away": away_team,
            "source_url": source_url,
            "status": "registered",
            "home_goals": -1,
            "away_goals": -1,
            "winner": "",
        }
        self.matches[match_id] = json.dumps(record)
        self.next_id = match_id + u256(1)
        return match_id

    @gl.public.write
    def resolve(self, match_id: u256) -> str:
        record = json.loads(self.matches[match_id])
        home = record["home"]
        away = record["away"]
        url = record["source_url"]

        def nondet() -> str:
            page = gl.nondet.web.render(url, mode="text")
            task = (
                "You are a football result verifier. Below is text from a web page "
                "about the match " + home + " vs " + away + ".\n"
                "Extract the FINAL full-time score. If the match has not finished "
                "or the score is not clearly stated, reply with finished=false.\n"
                "Reply with ONLY a JSON object, no other text, in exactly this format:\n"
                '{"finished": true, "home_goals": 2, "away_goals": 1}\n'
                "Page text:\n" + page[:4000]
            )
            raw = gl.nondet.exec_prompt(task).strip()
            start = raw.find("{")
            end = raw.rfind("}")
            data = json.loads(raw[start:end + 1])
            if not data.get("finished"):
                return json.dumps({"finished": False})
            return json.dumps({
                "finished": True,
                "home_goals": int(data["home_goals"]),
                "away_goals": int(data["away_goals"]),
            })

        result = json.loads(gl.eq_principle.strict_eq(nondet))
        if result["finished"]:
            record["status"] = "resolved"
            record["home_goals"] = result["home_goals"]
            record["away_goals"] = result["away_goals"]
            if result["home_goals"] > result["away_goals"]:
                record["winner"] = home
            elif result["away_goals"] > result["home_goals"]:
                record["winner"] = away
            else:
                record["winner"] = "draw"
        else:
            record["status"] = "not_finished"
        self.matches[match_id] = json.dumps(record)
        return json.dumps(record)

    @gl.public.view
    def get_match(self, match_id: u256) -> str:
        return self.matches[match_id]

    @gl.public.view
    def check_prediction(self, match_id: u256, pred_home: u256, pred_away: u256) -> str:
        record = json.loads(self.matches[match_id])
        if record["status"] != "resolved":
            return "unresolved"
        if int(pred_home) == record["home_goals"] and int(pred_away) == record["away_goals"]:
            return "exact_score"
        pred_winner = "draw"
        if int(pred_home) > int(pred_away):
            pred_winner = record["home"]
        elif int(pred_away) > int(pred_home):
            pred_winner = record["away"]
        if pred_winner == record["winner"]:
            return "correct_outcome"
        return "wrong"
