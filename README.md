# Bot Teleop — 2021

**2021** · ROS 1 Noetic · Gazebo · Sahayak turtle-bot

Keyboard teleoperation for two ROS 1 robots: the **Sahayak** four-wheel
differential-drive platform used in the IvLabs simulation stack, and the stock
**turtlesim** for comparison. The Sahayak nodes drive it by publishing
`std_msgs/Float64` velocities to the four wheel controllers:

```
/joint1_vel_controller/command    right back
/joint2_vel_controller/command    left back
/joint3_vel_controller/command    right front
/joint4_vel_controller/command    left front
```

## Contents

| | File | Node | Keys | Drive | Turn |
| --- | --- | --- | --- | --- | --- |
| **Teleop 1** | [`teleop/teleop_custom_keys.py`](teleop/teleop_custom_keys.py) | `teleopsahayak` | Chosen by the user at startup | ±2 | ±5 |
| **Teleop 2** | [`teleop/teleop_wasd.py`](teleop/teleop_wasd.py) | `teleopsahayak` | Hard-coded **W / A / S / D** | ±2 | ±5 |
| *earlier revision of 1* | [`teleop/teleopsahayak.py`](teleop/teleopsahayak.py) | `teleopsahayak` | Chosen by the user at startup | ±2 | ±2 |
| **Teleop 3** | [`teleop/turtlesim_teleop.py`](teleop/turtlesim_teleop.py) | `turtlesim_teleop` | Hard-coded **W / A / S / D** | 2.0 m/s | 1.5 rad/s |

`tests/` holds the harness and the ROS stub that execute these nodes without a ROS
installation — see [Verification](#verification).

## Teleop 1 — user-defined keys

`teleop_custom_keys.py` asks which key should mean forward, backward, turn right, turn
left and exit, then runs a `getch()` loop that publishes the matching wheel velocities.
Reading single raw keystrokes with `termios` means the robot responds immediately instead
of waiting for Enter.

| Key | Wheel velocities (rb, lb, rf, lf) | Motion |
| --- | --- | --- |
| forward key | `2, -2, 2, -2` | straight ahead |
| backward key | `-2, 2, -2, 2` | straight back |
| right key | `-5, -5, -5, -5` | rotate clockwise |
| left key | `5, 5, 5, 5` | rotate anticlockwise |
| exit key | — | exits the loop |

`teleopsahayak.py` is an earlier revision of the same node — identical apart from a
gentler turn speed (±2 instead of ±5), kept because it is the version that was submitted.

## Teleop 2 — hard-coded keys

`teleop_wasd.py` skips the prompts: W/A/S/D are baked in, the loop runs at
`rospy.Rate(1)`, and every non-mapped key republishes zero velocity so the robot stops
rather than coasting.

| Key | Wheel velocities (rb, lb, rf, lf) | Motion |
| --- | --- | --- |
| `w` | `2, -2, 2, -2` | forward |
| `s` | `-2, 2, -2, 2` | backward |
| `a` | `5, 5, 5, 5` | turn left |
| `d` | `-5, -5, -5, -5` | turn right |
| any other | `0, 0, 0, 0` | stop, prints `Invalid input` |

Both Sahayak variants were reconstructed from the original PDF source listings; the
listings split some assignments across lines, and only that formatting damage has been
repaired. The logic and velocities are as written.

## Teleop 3 — turtlesim

`turtlesim_teleop.py` is the counterpart for the stock ROS turtlesim. Where the Sahayak
nodes push four `Float64` wheel velocities, a turtlesim robot listens on
`/turtle1/cmd_vel` for a single `geometry_msgs/Twist`, so this node publishes
`linear.x` and `angular.z` instead:

| Key | Twist (linear.x, angular.z) | Motion |
| --- | --- | --- |
| `w` | `2.0, 0.0` | forward |
| `s` | `-2.0, 0.0` | backward |
| `a` | `0.0, 1.5` | turn left |
| `d` | `0.0, -1.5` | turn right |
| `q` | — | quit |
| any other | `0.0, 0.0` | stop |

It is included as the reference implementation of the same idea on a different robot,
and it is checked by the same harness as the Sahayak nodes.

## Verification

The nodes are checked by running them, not by reading them. `tests/fake_ros` is a
minimal stand-in for `rospy` / `std_msgs`, so the real node files execute — unchanged —
with every published velocity recorded:

```bash
python3 tests/verify.py
```

`tests/harness.py` starts each node in a pseudo-terminal, types the keys, and reads back
the messages it published. All four teleop scripts are checked against the tables above,
covering both message shapes — four `Float64` wheel velocities, and one `Twist`:

![Verification output](media/verification.png)

All 18 commands match, 4 of 4 scripts pass, 0 failures.

## Recording

No capture of the keyboard teleop sessions survives — those runs were checked live in
Gazebo and not recorded. Rather than invent a demo, what is committed is the verification
above plus a real recording of the **Sahayak turtle-bot driving in Gazebo**, from the same
simulation setup:

![Sahayak turtle-bot in Gazebo](media/turtlebot_simulation.gif)

Full recording: [`media/turtlebot_simulation.mp4`](media/turtlebot_simulation.mp4)

## Running

Requires a ROS 1 **Noetic** workspace with the Sahayak model, its controllers and a Gazebo
world (see the [IvLabs Sahayak project](https://ivlabs.in/maze-solver-2/)).

```bash
source /opt/ros/noetic/setup.bash
python3 teleop/teleop_custom_keys.py
```

The nodes are plain ROS 1 Python scripts — drop them into any catkin package and run them
with `rosrun`, or execute them directly as above with the workspace sourced.

## Notes

- Written against **ROS 1** (Noetic, Python 3). There is no ROS 2 code here.
- No ROS installation was available when this archive was assembled, so the nodes are
  checked through the stub above and have not been re-run against a live simulator.
- The maze-solving and wall-following work lives in its own repository, so it is not
  duplicated here.

## License

MIT — see [LICENSE](LICENSE). Code by Laeba Sayed, 2021. The Sahayak robot platform and
simulation environment belong to IvLabs, VNIT Nagpur.
