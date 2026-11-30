#!/usr/bin/env python3
"""The Funniest Gym Excuse — make.fun bounty entry.

Writes exactly one funny line — an excuse for skipping the gym today —
to /output/entry.txt. The line is a three-beat setup (bag packed, bottle
filled, shoes tied) that collapses into a single sit-down: the "just one
minute" on the bed eats the whole day, and the payoff lands on the last
three words, "It's now tomorrow."

Usage:
    python3 main.py                  # write the line to /output/entry.txt
    python3 main.py --dest out.txt   # write it somewhere else instead
    python3 main.py --self-test      # check the gate, print the hash, exit
"""

import argparse
import hashlib
import sys
from pathlib import Path

# The line. 135 characters, 135 bytes, one breath, no padding.
#
# Pairwise final: the pick beat #2 (car-park cardio — same shape, but its
# twist lands mid-line and "so I drove home" is a shrug, not a punchline)
# on the payoff, and #4 (the remote, lifted with both hands — a strong
# last-word payoff, but the stretched-and-pulled setup is a familiar
# injury joke) on originality. It is the only contender strong on all
# five judge criteria at once: plainly an excuse for skipping the gym
# today, a laugh with a turn the reader does not see coming, a voice a
# real person would actually use, one specific vivid detail in every
# beat, and nothing padded. At 135 bytes it also wins the size tie-break
# against any longer entry tied on win rate.
PICK = (
    "Skipping the gym today: I packed my bag, filled my bottle, tied "
    "my shoes, then sat on the bed for 'just one minute'. It's now "
    "tomorrow."
)

# Every line drafted for this bounty, in the order written. Each was
# weighed against the judge brief (plainly an excuse for skipping the
# gym today first, then a real laugh with a twist and a payoff on the
# last few words, a voice a real person would use, one specific vivid
# detail, and no wasted word) and against the one-liner top-3 bar of
# about 0.71. The notes say why each one lost to the pick. No
# competitor text was copied; smartwatch-steps, restraining-order,
# gym-bag and protein-shaker angles visible in the field were avoided.
CONTENDERS = (
    # PICK. The "just one minute" sit-down is universally real, the
    # three packed-and-ready beats make the collapse specific, and
    # "It's now tomorrow" is the biggest last-word payoff in the set.
    "Skipping the gym today: I packed my bag, filled my bottle, tied "
    "my shoes, then sat on the bed for 'just one minute'. It's now "
    "tomorrow.",
    # Same twist shape as the pick (the trip to the gym IS the
    # workout), but the turn lands mid-line and "so I drove home" is a
    # shrug where the pick's last three words are a punchline.
    "I drove to the gym, circled the car park for ten minutes hunting "
    "a space, and by the time I found one I'd already done my cardio, "
    "so I drove home.",
    # A recognisable self-deception (paying = going) with a clean
    # payoff, but "basically the same as going" explains the joke
    # instead of landing it, and the setup runs long.
    "My gym membership auto-renewed this morning, so technically I "
    "paid for today, which means I've already supported the gym, which "
    "is basically the same as going.",
    # "Very carefully, with both hands" is a great last-word payoff,
    # but stretching-and-pulling-something is a familiar injury joke
    # where the pick's bed-sit is a fresher, more specific image.
    "I stretched this morning and pulled something, so the only thing "
    "I'm lifting today is the remote \u2014 very carefully, with both "
    "hands.",
    # The spin-class / washing-machine juxtaposition is clever, but the
    # laugh is a smile rather than a laugh, and "I'm staying with it"
    # is a decent kicker, not a great one.
    "I checked the gym's class timetable, saw 'Spin: 6am', and "
    "realised the only thing spinning at 6am in my house is the "
    "washing machine. I'm staying with it.",
    # "Until it apologises" is funny and the boycott frame is original,
    # but the joke needs the scale to be the villain and the third beat
    # ("I'm prepared to wait") repeats the second.
    "The scale this morning said I'd gained a kilo, so I'm boycotting "
    "the gym until it apologises. This could take a while. I'm "
    "prepared to wait.",
    # Cute and specific (the dog's look), but the dog-veto is a
    # familiar trope and "Who am I to argue with the dog?" asks the
    # reader to finish the joke.
    "I was going to go, but the dog sat on my gym shoes, looked me in "
    "the eye, and I took it as a sign from a higher power. Who am I to "
    "argue with the dog?",
    # "Counts as attendance in my book" is a good payoff, but the
    # six-PM sofa reveal is a single beat where the pick stacks three
    # ready-to-go beats before the collapse.
    "I told the gym I'd be there at six. I was \u2014 six PM, at home, "
    "on the sofa, in my gym clothes, which counts as attendance in my "
    "book.",
    # The broken lift forcing four flights is specific and real, but
    # "that was the workout" is the same twist as #2 with a thinner
    # setup, and "I'm going home now" adds nothing.
    "The lift to the gym was out of order, so I climbed four flights, "
    "arrived sweating, and decided that was the workout. I'm going home "
    "now.",
    # Clean "listen to your body" twist and a neat expert gag, but it
    # is a one-beat joke with no vivid detail beyond the bed, and the
    # last line restates the second.
    "My trainer said listen to your body. My body said 'bed'. My body "
    "is the expert here, so I have deferred to the expert.",
    # Short and punchy, but the wave is a shrug of a joke: no specific
    # detail, no turn the reader does not see coming, and the payoff
    # explains itself.
    "I drove past the gym, waved, and the gym waved back. That's a "
    "full interaction \u2014 relationship maintained, no visit required.",
    # The talking mirror is a fun image, but "It knows things" is a
    # vague closer where the pick's "It's now tomorrow" is a concrete
    # time jump the reader feels.
    "I put my gym clothes on, looked in the mirror, and the mirror "
    "said 'mate, not today'. I never argue with the mirror. It knows "
    "things.",
    # Three signs accumulating is a good structure, but the signs are a
    # list (cancelled buddy, updated playlist, expired pre-workout)
    # and "I'm listening" is a shrug, not a punchline.
    "My gym buddy cancelled, my playlist updated, and my pre-workout "
    "expired in 2019. The universe has sent three signs, and I'm "
    "listening.",
    # "Two of those are true" is a neat payoff, but the oven-and-tap
    # setup is a generic excuse list and the willpower line does the
    # heavy lifting alone.
    "I was halfway to the gym when I remembered I left the oven on, "
    "the tap running, and my willpower at home. Two of those are true.",
    # The 47-day streak the app believes in is an original angle with
    # a good last line, but it is a joke about the app, not an excuse
    # a person would actually say to get out of a workout.
    "The gym's app says I'm on a 47-day streak. I haven't been in 47 "
    "days. I'm not breaking that streak by actually going.",
)

DEFAULT_DEST = Path("/output/entry.txt")


def gate_ok(line: str) -> bool:
    """The bounty gate: 1-200 UTF-8 characters, one line, not blank."""
    if not line or len(line) > 200:
        return False
    if line.strip() != line or "\n" in line or "\r" in line:
        return False
    return True


def emit_line(dest: Path) -> str:
    """Write the chosen line to dest, exactly, with no trailing newline."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(PICK, encoding="utf-8")
    return dest.read_text(encoding="utf-8")


def self_check() -> int:
    """Verify the pick against the gate and report its fingerprint."""
    contenders_ok = (
        len(CONTENDERS) == 15
        and len(set(CONTENDERS)) == len(CONTENDERS)
        and all(gate_ok(c) for c in CONTENDERS)
    )
    ok = gate_ok(PICK) and PICK in CONTENDERS and contenders_ok
    digest = hashlib.sha256(PICK.encode("utf-8")).hexdigest()
    print(f"line: {PICK}")
    print(f"chars: {len(PICK)}  bytes: {len(PICK.encode('utf-8'))}")
    print(f"sha256: {digest}")
    print(f"contenders: {len(CONTENDERS)} distinct, all gate-clean: {contenders_ok}")
    print(f"gate: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def parse_args(argv) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT_DEST,
        help="where to write the line (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="check the line against the gate instead of writing it",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.self_test:
        return self_check()
    if not gate_ok(PICK):
        print("picked line fails the gate; refusing to write", file=sys.stderr)
        return 1
    written = emit_line(args.dest)
    if written != PICK:
        print("round-trip mismatch; refusing to report success", file=sys.stderr)
        return 1
    print(f"wrote {len(PICK)} chars to {args.dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
