# Directing a short

Start plans with `"style": "cinema"`. This mode uses depth-tested 3D geometry, directional light, shadows and a moving perspective camera. It needs OpenGL 3.3. If initialisation fails, `--classic` uses the simpler CPU portrait stage and loses camera cuts, props, partners and action. Tell the creator when using that fallback.

## A beat is a camera decision

```json
{"text":"I found the key.","shot":"insert","pose":"point","prop":"key","action":"idle"}
```

Place these fields in individual beats. Use `"zoom": 1` initially. The camera moves a little within each beat.

| Field | Choices |
| --- | --- |
| scene | night skyline, garden or studio (use `night`, `garden` or `studio`). For the fox sequence use `gate` for a glass door, `mirror` for the matching reverse setup and `exit` for an open frame. |
| shot | `wide` for geography, `medium` for speech, `side` for a profile, `reaction` for disbelief, `insert` for the chest or prop, `pair` for two characters. |
| action | `idle`, `hop`, `enter` from left, `dash` out right, `turn` away. Let the movement finish. Change the next camera to avoid a position jump. |
| prop | `phone`, `carrot`, `key` or `letter` puts an object in the raised paw. Omit for empty paws. Use the `radio` pose for a walkie-talkie. |
| partner | A second species for `pair`, e.g. `"partner":"rabbit"`. Omit for a synchronised mirror twin. The main animal speaks. |
| turn, x | Optional yaw in radians from -3.14 to 3.14 and horizontal placement from -240 to 240. Check the composition. |

The fox example also has two dedicated shots. `reverse` looks over the fox’s shoulder at its reflection. `reveal` looks back at the doorway. Pair `reveal` with `exit` only for the stolen-door gag. Use a different visible payoff for a different story.

## Start with what the audience sees

1. Show the problem immediately. Give the character a concrete goal. Choose a prop, second character or visible environmental change that causes the problem.
2. Stage the setup, proof and reaction separately. For example a late rabbit opens a letter, sees a bear already waiting in the garden, then hides behind the letter. Extend the prop animation locally if required. Keep clothing and props consistent.
3. Use short spoken phrases. Put a new visual idea on a change in meaning, roughly every two to four seconds. Let the viewer read a wide shot before moving close. Keep the punchline in the picture.
4. Review stills of the hook, prop, turn and payoff at phone size. Adjust zoom or position for long ears and extended paws. Play back the final line with sound.

