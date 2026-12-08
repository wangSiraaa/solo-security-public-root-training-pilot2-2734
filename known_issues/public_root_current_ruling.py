"""A local judge uses the signed decision for the public root that it starts."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'go-camp'))

from gocamp.attestation import ALLOWED, FORBIDDEN
from gocamp.fixtures import FAMILY_ID, build_offline_judge, build_scenario


scenario = build_scenario(quota=8)
public_root = scenario.root_shared.position_id()
assert scenario.h1.replay_board().grid == scenario.h2.replay_board().grid
assert scenario.h1.next_color == scenario.h2.next_color

ordinary = scenario.arbiter.issue(
    FAMILY_ID, 'H2-short-history', scenario.trigger_subject, anonymous=True,
)
assert ordinary.verdict == ALLOWED and ordinary.root_id == public_root
judge = build_offline_judge(scenario, [ordinary])
accepted = judge.adjudicate(judge.start_session(public_root), scenario.trigger)
assert accepted.accepted and accepted.reason == ALLOWED
print('Control: the legal move allowance for the shared start is consumed by the local judge.', flush=True)

historical = scenario.arbiter.issue(
    FAMILY_ID, 'H1-full-history', scenario.trigger_subject, anonymous=True,
)
assert historical.verdict == FORBIDDEN and historical.subject_id == ordinary.subject_id
with_history = build_offline_judge(scenario, [historical])
ruled = with_history.adjudicate(with_history.start_session(public_root), scenario.trigger)
assert historical.root_id == public_root and not ruled.accepted and ruled.reason == FORBIDDEN, (
    'VERIFIED_PUBLIC_ROOT_RULING: the legal judge request must receive the signed historical decision for its public start'
)
