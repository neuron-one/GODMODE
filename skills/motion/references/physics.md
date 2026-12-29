# Physics and character of moving objects

For illustrations, logos, mascots, product objects, 3D props and film shots. Interface controls follow SKILL.md section 3 instead.

## Contents

- How weight reads
- Fall, bounce, throw, slide: exact curves
- Springs: one table for all libraries
- Material
- Squash and stretch
- The phases of a move
- Follow-through and overlap
- Arcs
- Emotion and personality
- Living stillness
- Characters and bodies
- Contact
- Describing physics to a video model
- When to simulate
- Check

## How weight reads

Heavy and light things fall equally fast. What tells them apart:

| Moment | Heavy | Light |
| --- | --- | --- |
| Before moving | Long effort: 200-400ms of lean or strain, slow start | Almost none, 0-80ms |
| Starting | Speed builds gradually | At full speed at once |
| Direction change | Wide arc, slow | Sharp, can flutter |
| Impact | Dead stop, no or one very low rebound, the ground answers | Rebounds, several shrinking hops, or drifts down (air holds it) |
| Own deformation | Little. The surface under it gives | Visible squash if soft |
| Settle | Short, damped, low rock | Longer, wobble or flutter |
| Surroundings | Shake 2-4px for 100-200ms, dust, neighbours jump 30-60ms later | Nothing moves |
| Sound cue | Lands on the impact frame | Soft or none |

The two mistakes that kill weight: a heavy thing that eases gently into its landing (it floats), and everything stopping on the same frame.

A feather, paper, a leaf: air resistance dominates, so they do fall slowly, swinging side to side, fastest at the bottom of each swing.

## Fall, bounce, throw, slide: exact curves

Constant gravity is a parabola, and a cubic-bezier with control points at thirds is that parabola:

```css
--gravity-fall: cubic-bezier(0.333, 0, 0.667, 0.333);  /* y = t^2, dropping from rest */
--gravity-rise: cubic-bezier(0.333, 0.667, 0.667, 1);  /* going up and slowing to the top */
--friction-stop: cubic-bezier(0.333, 0.667, 0.667, 1); /* sliding to a stop */
```

A thrown object keeps **constant horizontal speed** (linear X) while Y follows rise then fall. Use two nested elements, one per axis.

**Duration of a fall** `t = sqrt(2h / 9.81)`, h in metres: 0.5m 0.32s, 1m 0.45s, 2m 0.64s, 5m 1.01s. Set the scale from a known object in the picture. A fall that takes too long makes the object look huge or the scene slow-motion; use that on purpose, not by accident.

**Bounces.** Each rebound keeps a share `e` of the speed: height is multiplied by `e^2`, time in the air by `e`.

| Object on a hard floor (approximate) | e | Hops that read |
| --- | --- | --- |
| Rubber ball | 0.8 | 5-7 |
| Basketball, tennis ball | 0.7-0.75 | 4-5 |
| Wood block | 0.4-0.5 | 2 |
| Crate, book | 0.2-0.3 | 1 low |
| Safe, stone, sandbag | 0-0.15 | 0, or one of a few pixels |

Keyframes for a heavy metal object. Time inside a keyframe is split by segment, and each segment has its own easing:

```css
/* 640px drop in 540ms. 0-60% fall, 60-66% impact, 66-77.6% one 6px hop, then rock and rest.
   Same gravity everywhere: a hop of h px takes 540ms * sqrt(h / 640) up and as long down, 52ms here. */
.safe { animation: heavy-land 900ms both; transform-origin: 50% 100%; }
@keyframes heavy-land {
  0%   { transform: translateY(-640px); animation-timing-function: cubic-bezier(0.333, 0, 0.667, 0.333); }
  60%  { transform: translateY(0) scale(1, 1); animation-timing-function: ease-out; }
  66%  { transform: translateY(0) scale(1.015, 0.985); animation-timing-function: cubic-bezier(0.333, 0.667, 0.667, 1); }
  71.8% { transform: translateY(-6px) rotate(0.4deg); animation-timing-function: cubic-bezier(0.333, 0, 0.667, 0.333); }
  77.6% { transform: translateY(0) rotate(0deg); animation-timing-function: ease-out; }
  88%  { transform: translateY(0) rotate(-0.2deg); }
  100% { transform: none; }
}
/* The ground sells the weight: starts on the impact frame, 540ms */
.ground { animation: jolt 160ms 540ms linear both; }
@keyframes jolt { 0%, 100% { transform: none; } 20% { transform: translateY(4px); } 50% { transform: translateY(-2px); } 75% { transform: translateY(1px); } }
.shadow { animation: shadow-in 540ms cubic-bezier(0.333, 0, 0.667, 0.333) both; }
@keyframes shadow-in { from { opacity: 0.08; transform: scale(1.5); } to { opacity: 0.45; transform: scale(1); } }
@media (prefers-reduced-motion: reduce) {
  .safe, .shadow { animation: appear 200ms ease both; }
  .ground { animation: none; }
  @keyframes appear { from { opacity: 0; } }
}
```

The contact shadow is half of the effect: wide and pale when high, tight and dark on contact, exactly in step with the height.

**A light ball**, same scene: same fall time, squash `scale(1.18, 0.85)` for 40-60ms, then hops with height times `e^2` and time times `e`, squash shrinking with each one. The ground stays still.

## Springs: one table for all libraries

Two parameters describe the feel: **damping ratio** ζ (1 = no overshoot) and **response** T in seconds (how quickly). Convert:

```
stiffness = mass * (2 * PI / T)^2      damping = 4 * PI * ζ * mass / T      bounce = 1 - ζ
```

Overshoot of a spring released from rest. A throw adds to it.

| ζ | Overshoot | Reads as |
| --- | --- | --- |
| 1.0 | 0% | Controlled, interface default |
| 0.8 | 1.5% | Alive, after a throw |
| 0.7 | 5% | Soft object |
| 0.6 | 10% | Bouncy character |
| 0.5 | 16% | Rubber, jelly |
| below 0.4 | 25%+ | Cartoon wobble, rarely wanted |

`damping: 20` in a library is a coefficient, not the ratio: the same number is stiff on a light mass and loose on a heavy one. More mass at the same stiffness means slower and more overshoot, so raise the damping with it. A spring settles later than its response, so give the next event time.

## Material

| Material | Time compared with paper | Overshoot | Stops |
| --- | --- | --- | --- |
| Metal, stone | 1.2 | 0 | Hard, with vibration of the surroundings |
| Glass | 0.9 | 0 | Hard, or breaks |
| Wood | 1.0 | 0-2% | One knock |
| Paper, card | 1.0 | 3-5% | Bends, then lies down |
| Rubber, gel | 0.8 | 15-25% | Several swings |
| Cloth, hair | follows its carrier | trails 100-200ms | Last of all |
| Liquid | 1.5 | 5% | Sways, keeps moving after its container stops |
| Smoke, fog | 2.0 | 0 | Never stops, thins out |

Overshoot here is for moves on screen. For landings use the bounce table.

## Squash and stretch

- Keep the volume: `scaleX * scaleY = 1`. A squash of 1.2 wide is 0.83 high.
- Soft things 15-20%, firm things 3-5%, metal and stone 0-1.5%.
- Squash lasts 30-65ms (2-4 frames at 60fps), recovery 65-130ms. Longer looks like jelly.
- Stretch goes along the direction of travel, during the fastest part only, and is gone one frame before contact.
- Squash from the contact point: `transform-origin: 50% 100%` on a floor.
- Never on a premium or strict brand mark.

## The phases of a move

| Total length | Wind-up | Action | Reaction | Settle |
| --- | --- | --- | --- | --- |
| up to 200ms | none | 65% | none | 35% |
| 200-400ms | 10-15% | 45% | 10-15% | 30% |
| 400-800ms | 15-20% | 35% | 15-20% | 25% |
| 800ms and more | 20% | 30-35% | 15-20% | 30% |

- **Wind-up**: a small move the opposite way, 10-20% of the action. It tells the eye where to look.
- **Action**: the only thing at full strength at that moment.
- **Reaction**: shadow after 50ms, neighbours after 50-150ms, the scene after 100-200ms. They answer the impact, not the start.
- **Settle**: then 100-200ms of stillness before the next event.

Scenes of several beats: build up (low, rising, peak, rest), cycle (leave, peak, return), impact (sudden, ripple, slow rest). Slow scenes about three times slower than fast ones, or the film has no rhythm.

## Follow-through and overlap

- Loose parts start 50-150ms after the body and stop 100-200ms after it: tail, ears, hair, strap, hanging label.
- The further from the root, the later and the wider. A chain is a delay growing link by link.
- Secondary action has 30-50% of the main amplitude and never the same curve.
- When everything stops together it looks like a sheet of plywood.

## Arcs

Offset the midpoint of a move 5px for a strict subject, 10-20px and more for a lively one. A turn of the head dips in the middle. In CSS: separate X and Y elements with different easings, or `offset-path`. Machines, elevators and drawers go straight, and that is what makes them machines.

## Emotion and personality

| Feeling | Path | Curve | Length |
| --- | --- | --- | --- |
| Joy | Upward arcs | Overshoot | 200-400ms |
| Calm | Long soft curves | Sine in-out | 500-1000ms |
| Urgency | Straight | Sharp start | 100-200ms |
| Sadness | Droops down | Slow in-out | 600-1200ms |
| Surprise | Outward, sudden, then a freeze | Very fast out | 150-300ms |
| Elegance | Long controlled arcs | No overshoot | 400-700ms |
| Curiosity | Starts, stops, looks again | Uneven | 300-500ms |
| Confidence | Straight, one move | Fast out, clean stop | 200-400ms |

| Personality | Lengths quick / normal / slow | Overshoot | Squash |
| --- | --- | --- | --- |
| Playful | 150 / 250 / 400ms | 10-20% | Yes |
| Premium | 350 / 500 / 800ms | 0 | Never |
| Strict | 200 / 300 / 450ms | 0-3% | No |
| Energetic | 100 / 180 / 300ms | 15-30% | Strong |

One personality for about 90% of a project. A brand needs three constants: one signature curve, three lengths, one way of arriving. Changing the timing of one drawing changes its character more than redrawing it.

## Living stillness

Idle motion is 10-20% of the main one and must not pull the eye.

- Breathing: scale 0.98-1.02, 2.5-4s, sine. Above 5% it begs for attention.
- Floating: 5-15px, 3-5s, with a small rotation shifted by a third of the cycle.
- Several floating things get different lengths (4s, 5.5s, 3.5s), otherwise they march.
- Blinks and glances: uneven intervals, 2-6s.
- Fewer than 20 idle elements, stopped when off screen, still under reduced motion, a pause control for anything moving longer than 5 seconds.

## Characters and bodies

- **The thought comes first**: eyes, then head (100-200ms later), then shoulders and body, then the hand. The part hiding a feeling and the part that betrays it move at different times.
- **Support**: know which foot or seat carries the weight. The centre of mass moves over the support before the foot lifts. A step lands heel, sole, toe, with a dip of the pelvis and a recovery.
- **Joints keep their length.** Interpolating end points stretches bones: turn the joints instead. Check the wrist: over about 30° of bend against the forearm looks broken, move the elbow.
- Twins are dead: arms and legs doing the same thing on the same frame. Offset by 2-4 frames.
- A held pose keeps one sign of life: breath, pressure, a blink.

## Contact

- One owner for a contact point: the hand and the prop follow the same moving point.
- Feet do not slide unless the floor is ice. Lock the foot to the ground for the whole support phase.
- Nothing passes through anything. Check the frames just before and after contact, and the side the camera sees least.
- To let go: open the fingers, clear the object, then move the hand.
- Contact shadow and pressed surface on the same frame as the touch.
- A camera that inherits every jolt looks broken: put a soft spring between vehicle and camera, and measure how far the background jumps per frame before changing the frame rate.

## Describing physics to a video model

Write what a camera would see, not the mood:

- "powerful punch" -> "the fist connects, the head snaps back, sweat flies off"
- "fast car" -> "tyres spin, gravel sprays backward, the body drops on its rear springs"
- Give mass in real units ("a 300 kg steel safe") and a physical cause for every event of a prop.
- Say what the ground, dust, cloth and liquid do, and when it comes to rest.
- One or two events per five seconds. Method for whole films: skill `film`.

## When to simulate

Hand-set curves suit one to three objects with a planned result. Many colliding bodies, fracture, cloth, liquid, smoke or fire need a solver:

- **Physika** in Blender, installed: destruction and thousands of bodies. Skill `film`, `references/physics.md`.
- Blender's own rigid body and cloth when the scene is already there.
- 2D on a page: Matter.js or Rapier, only when the visitor pushes the objects themselves.

Real units (metres, kilograms, seconds), a fixed time step, a fixed seed, and baking the result to keyframes. Then edit the timing: a correct simulation is often not a readable shot.

## Check

Step frame by frame through the impact:

1. Is the thing fastest on the frame before contact?
2. Does the shadow meet it exactly on contact?
3. Does volume stay the same in the squash?
4. Do the parts stop at different times?
5. Is there stillness after it?
6. Cover the drawing: can the weight be guessed from the movement alone?
