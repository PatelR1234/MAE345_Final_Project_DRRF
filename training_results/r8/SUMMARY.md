# Round r8 (Dec 13 afternoon): the r3 recipe + a third group's demos from ANOTHER ROOM

New data: `raw_drone_recordings_trials_69-91.zip` -> `third_team_data/` (git-ignored, extracted path-checked).
A third group, recorded in a different room (yellow-green end wall, box marked "END", pink / orange poles, net),
same camera setup (640x480, crop 110, ~17.6 Hz). No duplicates of our, the staff's or the other team's data.
- Usable: trials 69-85 (17): forward / sideways / diagonal keys only, heading within +-4 deg, steady height.
- Excluded: 86-91 (6): yaw keys, heading swings up to 60 deg. Our policy has no yaw class and flies at a fixed
  heading, so those frames would teach views and labels it never meets.
- Split: 11 train (`train_data/thr_11`), 6 held out (`train_data/heldout_third`: 70 73 76 79 82 85);
  all 17 as `heldout_third_all` / `thr_17` (all-data finals).

First, every older model on all 17 (`../r7/third_room_zoo/`): everything scores lower in that room, r4 > r3
there (opposite of the Dec 12 flights: this room tests transfer to a new room, not demo day in ours), and r5
predicts hover on 60% of frames.

Recipe = r3's (fine-tune `mnv3_all.pt`, lr 1e-4, `--aug robust`, label smoothing 0.2, 9 epochs), 2 seeds:
- `ft_comb1thr` = staff + own + new room (`train_data/comb1_thr`): the other team's trials stay out-of-team
- `ft_oth1thr` = staff + own + other team + new room (`train_data/oth1_thr`)

## Results (`benchmark/report.md`; net = same-way - wrong-way turn %, of pilot-turn frames, flight settings)

| model | new room held-out (6) | other team held-out | own held-out | predicts hover |
| --- | --- | --- | --- | --- |
| **r8 ft_comb1thr s1 (best r8)** | **62.4** | 61.5 | 58.8 | 5-9% |
| r8 ft_comb1thr s0 | 58.7 | 59.4 | 56.7 | 6-8% |
| r8 ft_oth1thr s1 | 56.1 | in training | 61.2 | 28-43% |
| r8 ft_oth1thr s0 | 55.6 | in training | 58.1 | 26-42% |
| r3 ft_comb1_e9 s0 / s2 (reference) | ~47 | 62.2 / 60.9 | 59.0 / 59.2 | ~5% |
| r7 best (othown2 s0) | 47.9 | 63.0 (in training) | 63.4 | 36% |

**Best r8: `r8__ft_comb1thr_e9_rob_ls2_s1`** (copied to `models/`). The new room's 11 training trials give +12-15
net on that room's unseen trials, while our-room numbers stay level with r3 (other team -0.7 to -1.5, own
-0.4 to -2.3: within seed noise). Slightly weaker on re-coloured frames (same-way on own demos ~49.5 vs ~53 for r3);
lighting and static about equal. The second room is the first extra data that helped.
`oth1thr` (with the other team's data) has the hover bug (26-43%) and is worse under every perturbation: dropped.

Not flown. Fly order unchanged (r3 pick, then r6 all-data s20) until r9 (hover fix) and the all-data finals.
Latency here 18-19 ms (r9 was training on the same machine at the time).
