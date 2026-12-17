---
title: Can a Fiber Laser Make a Circuit Board? Part 1: Establishing the Limits
seo_title: Can a Fiber Laser Make a PCB? Testing the Limits, Part 1
social_title: Can a Fiber Laser Make a Circuit Board? Part 1: Establishing the Limits
short_title: Fiber Laser PCB, Part 1
series: The Bad Audio Lab
dek: Before I trust a fiber laser with a real circuit board, I want to know where it stops working.
feature_text: One test coupon, seven line widths and a meter. Where does a fiber laser stop making usable copper?
summary: A broadcast engineer tests how small a fiber laser can go on copper-clad FR4 with a single test coupon, a multimeter and some honest failures.
date: 2026-12-16
published_at: 2026-12-16T22:23:18-05:00
author: Bad Audio Guy
hero_layout: wide
hero_image: assets/projects/fiber-laser/photo-coupon-hero.jpg
hero_small: assets/projects/fiber-laser/photo-coupon-hero-800.jpg
feature_image: assets/projects/fiber-laser/photo-coupon-hero-800.jpg
hero_alt: The finished V1 test coupon, a laser-etched copper-clad board on a dark mat. Seven circles run across the top, seven straight traces sit at left, with a comb, a serpentine, a pad footprint and three squares around them. The two smallest circles are crossed out in pen.
og_image: assets/projects/fiber-laser/photo-coupon-og-1200x630.jpg
og_image_alt: The laser-etched Bad Audio Guy PCB test coupon, showing the row of isolation rings, the straight traces and the comb pattern.
related:
  - All features | projects/
---

## The Question

Can a fiber laser make a circuit board?

I think it can. I'm not sure it can make a *good* one, and I'm even less sure about the kind of board I actually want, which is one I can solder a guitar pedal onto.

So this series is going to be an experiment, not a tutorial. I'm not going to hand you a perfected recipe, because I don't have one. What I have is a laser, some copper-clad board, a multimeter, and a growing pile of questions. Part 1 is about finding out where things stop working.

## A Word of Caution

This article documents my own experimental work in the Bad Audio Lab. It is not a fabrication tutorial, a validated manufacturing process, or a recommendation to duplicate my equipment setup or laser settings.

High-powered fiber lasers can cause permanent eye injuries, burns and fires. Reflections from copper and emissions from fiberglass-reinforced epoxy materials present additional hazards.

Do not attempt this process unless the equipment and material are approved for the application and appropriate laser safety controls and extraction have been professionally evaluated.

The results presented here are preliminary. Neither the safety arrangements nor the finished circuit boards have been independently validated.

I'm sharing what I learned, including what didn't work — not telling anybody how to reproduce it.

I'm just an idiot in a garage who does stuff and puts it on the internet. Sometimes it works. Sometimes it doesn't. Either way, you're probably going to read about it.

## Why Start With a Test Coupon?

The obvious move would be to draw a circuit, burn it onto a board and see what happens.

I've done enough troubleshooting for a living to know how that goes. If the board doesn't work, I won't know why. Was it the design? The laser settings? The material? A trace that looked fine but wasn't? Too many variables at once.

So instead of a circuit, I used a test coupon: a single 100 × 70 mm layout that asks the laser one question at a time. How thin a gap can it cut to isolate one piece of copper from another? How thin a trace can it leave standing? Can it clear a large area cleanly?

Establishing practical limits before building anything feels backwards, but it's the same reason you check a cable before you blame the camera.

## What I Used

The coupon was designed collaboratively by me and Scout (ChatGPT). The laser is an OMTech fiber laser, and this is what it looks like.

::: figure
image: projects/fiber-laser/photo-omtech-fiber-laser.jpg
alt: An OMTech fiber laser on a metal cart, with a galvo head on a column above a base plate, a flexible fume-extraction duct, an emergency stop button and a laser warning label. A second machine and more ducting are visible behind it.
caption: The OMTech fiber laser used for the coupon, with its fume-extraction duct and emergency stop. This photograph shows the machine. It doesn't demonstrate an adequately protected operating setup, and I'm not claiming it is one.
:::

::: specs The setup (as reported)
Laser | OMTech 50W Q-switched fiber laser | Reported
Software | LightBurn Pro 2.1.04, device profile "JCZFiber 110" | Confirmed
Material | Single-sided ½-ounce copper-clad FR4 | Reported
Layer mode | Fill | Confirmed
Speed | 800 mm/s | Confirmed
Power | 45% | Confirmed
Frequency | 45 kHz | Confirmed
Passes | 3 | Confirmed
Fill interval | 0.10 mm | Confirmed
Displayed processing time | 1 minute 12 seconds | Confirmed
Electrical testing | Meter in continuity / diode-test mode | Reported
:::

"Confirmed" here means the number is visible in my LightBurn screenshot, or I've confirmed it myself. It doesn't mean it's a good setting, and it's not a measurement of what the laser actually delivered. It means that's what I ran.

::: figure
image: projects/fiber-laser/lightburn-settings-panel.jpg
alt: Cropped LightBurn screenshot. Layer C00 is in Fill mode at 800 mm/s and 45 percent. Pass count 3, interval 0.1000 mm, frequency 45.0 kHz. The Laser panel below shows Busy 1:12 at 100 percent.
caption: The original LightBurn settings from the test run, cropped from my screenshot of December 16, 2026. Speed 800 mm/s, power 45%, 3 passes, 0.10 mm interval and 45 kHz. The Laser panel shows 1:12.
:::

## The Coupon

The coupon has six groups of features. Each one is there to answer a specific question.

::: figure
image: projects/fiber-laser/coupon-v1-design-reference.png
alt: Illustrated reference drawing of the PCB test coupon V1 showing six labelled groups of features: isolation rings, straight traces, interleaved combs, a serpentine, a DIP-8 pad footprint and three removal squares.
caption: The V1 test coupon design reference. This is a drawing of what I asked the laser to make, not a photograph of what it made. The copper color is illustrative.
:::

::: specs What each group is asking
A, Isolation rings | Seven rings, gap widths 1, 0.75, 0.5, 0.4, 0.3, 0.2 and 0.15 mm. Can the laser separate an island from the surrounding copper? | Configured
B, Straight traces | Seven traces, same seven widths. Does a thin line of copper survive and still conduct? | Configured
C, Interleaved combs | 1 mm teeth with nominal 0.50 mm gaps. Do neighboring traces stay separate? | Configured
D, Serpentine | A 1 mm trace, about 222 mm long. Does a long path stay continuous without shorting to its neighbors? | Configured
E, DIP-8 pads | 2.54 mm pitch, 7.62 mm row spacing, 1.80 mm pads. Does a real chip footprint come out usable? | Configured
F, Removal squares | 5, 7 and 10 mm squares. Does the laser clear area evenly? | Configured
:::

Every dimension in that table is what I drew, not what I measured. I'll come back to that.

::: figure
image: projects/fiber-laser/lightburn-coupon-layout.jpg
alt: LightBurn view of the coupon layout. Black areas are the parts the laser removes. Seven rings across the top, seven traces at left with the thinnest one rendering as a dotted line, a comb at upper right, a serpentine at lower left, a pad footprint and three squares.
caption: The coupon as LightBurn sees it. Black is what the laser removes. The thinnest trace in the stack already looks dotted in the software preview. I don't know whether that's just how the software draws a line that thin or a hint of something real, so I'm noting it and moving on.
:::

## What Worked

Before the full coupon, I ran a simple circular isolation experiment to see whether the laser could electrically separate a circle of copper from the rest of the board. It worked: no continuity across the isolation feature. That was enough to make me think this might be worth the trouble.

On the full coupon:

- **Isolation rings** from 1 mm down to 0.30 mm passed.
- **Straight traces** from 1 mm down to 0.30 mm passed.
- The remaining features (combs, serpentine, pad footprint, removal squares) passed the initial checks that applied to them.

I used two different meter checks, and they ask opposite questions.

::: gallery
image: projects/fiber-laser/photo-test-isolation.jpg
kind: photo
title: ISOLATION TEST
caption: Probes positioned to test isolation across a ring. The ring is supposed to separate the island from the copper around it, so a good result is no connection.
alt: A hand holding two meter probes with the tips on either side of one of the circular isolation rings on the etched board.

image: projects/fiber-laser/photo-test-continuity.jpg
kind: photo
title: END-TO-END CONTINUITY TEST
caption: Probes on the pads at the two ends of a straight trace. The trace is supposed to carry the connection, so a good result is a connection.
alt: A hand holding two meter probes with the tips on the pads at either end of one of the straight traces on the etched board.
:::

"Passed" means my meter said what I wanted it to say, using continuity and diode-test mode. I didn't record resistance readings or the meter's threshold, so I can't give you numbers, and the photos don't show the meter's display.

## The Results, Feature by Feature

All seven nominal sizes on the coupon, for both the rings and the traces. "Nominal" means the size I drew in the design, not a measured size.

::: specs Results by nominal feature size
1.00 mm | Ring: passed. Trace: passed. | Reported
0.75 mm | Ring: passed. Trace: passed. | Reported
0.50 mm | Ring: passed. Trace: passed. | Reported
0.40 mm | Ring: passed. Trace: passed. | Reported
0.30 mm | Ring: passed. Trace: passed. | Reported
0.20 mm | Ring: failed. Trace: marginal, and I wouldn't trust it. | Reported
0.15 mm | Ring: failed. Trace: failed. | Reported
:::

The 0.30 mm features are the smallest nominal dimension that passed on this coupon. That is all it means. It is one run on one board, and it is not a validated production limit.

For my first real board design, I'm going to stay at **0.50 mm or wider** until I've measured what the laser actually produces and seen the result repeat. That's a provisional rule for starting designs, not a specification.

## What Didn't

The thin stuff fell apart, more or less where you'd expect. The 0.20 and 0.15 mm rings failed, and the two smallest rings on the board are crossed out in pen. The 0.15 mm trace failed too.

The 0.20 mm trace is the awkward one. I consider it unreliable: marginal, and not something I'd trust. I haven't worked out why, and I'm not going to tell you it passes or fails, because I don't know which of those is the honest answer. A feature I can't trust is a feature I can't design around. I know a few things like that. Mostly connectors.

::: figure
image: projects/fiber-laser/photo-closeup-rings-and-traces.jpg
alt: Close-up of the upper right of the etched board. The thin straight traces and their end pads are at upper left, the comb is below them, and a column of rings runs down the right edge. The bottom two rings are crossed out in pen.
caption: A closer look at the thin traces and the last of the rings. The two smallest rings are crossed out in pen. Those are the rings that failed.
:::

## What I Think Might Be Happening

I noticed something I didn't like: it looks like the laser may have removed more than copper. There are signs of what I think is excessive substrate removal, meaning it may have cut into the FR4 underneath.

::: figure
image: projects/fiber-laser/photo-closeup-substrate-texture.jpg
alt: Close-up of the etched board showing the comb and several rings. The cleared areas look dark and rough compared with the smooth copper around them.
caption: Up close, the cleared areas are dark and rough compared with the copper around them. I can't tell from a photograph how much material came off or how deep the laser went.
:::

I also suspect variation in focus, spot size or delivered energy across the laser's marking field, especially toward the edges. In other words, the laser might not be doing exactly the same thing across the whole 100 × 70 mm area. But "suspect" is as far as I can honestly go.

There's a catch in my own coupon. The ring gaps get narrower toward the right-hand side of the board, and the ones that failed are the two on the far right. Size and position in the field changed together, so I can't tell which one is responsible. Maybe the laser can't make a gap that small. Maybe it can, but not out there. My coupon can't separate those two ideas.

::: finding Current investigation status
observed: Possible excessive removal of the FR4 substrate under the lasered areas. The smallest rings failed and the 0.20 mm trace was marginal. The failed rings are also the ones farthest to the right on the board.
interpretation: The laser may be removing more material than needed, or may behave differently at different positions in its field. Neither idea is established, and on this coupon feature size and field position are confounded.
confidence: Low. I have not measured the features, compared positions or checked the depth of removal.
disprove: Measured feature dimensions that match the design, the same results at several positions on the bed, and a substrate that is intact under a microscope.
:::

I'm putting this in the article rather than hiding it because it's the most useful result. If the substrate is being damaged, that affects the board's strength and whether I can trust the thin traces at all.

## What I Still Don't Know

A long list, honestly.

- **Actual feature sizes.** I have the sizes I asked for. I haven't measured what the laser produced.
- **Repeatability.** One run on one board. I don't know yet whether a second run looks the same.
- **Substrate integrity.** I haven't checked how deep the laser cut or whether the FR4 is weakened.
- **Position effects.** I haven't tested whether the same feature behaves differently in a different part of the field.
- **Why the small ones failed.** Is it spot size, heat, the 0.10 mm interval, focus, or something else? And what exactly is going on with the 0.20 mm trace?
- **That dotted line.** Whether the dotted look of the thinnest trace in the software means anything.

The next test I want to run is the obvious one: the same features at different positions in the marking field, with everything else unchanged.

None of the settings above should be treated as a validated process. They're just what I ran, and what happened.

## Why Limits Matter

Here's why I did it this way. If the laser can't reliably make a 0.30 mm gap, then I shouldn't draw a circuit that depends on a 0.20 mm one. Establishing practical limits first means that when I do design a board, I design inside what the process can do, not what I hope it can do.

That's why I'm starting real designs at 0.50 mm or wider, with the 0.30 mm result as the edge I'm still testing, not a limit I'm declaring.

## Where This Is Going {#series}

1. **Part 1, Establishing the Limits** (this article)
2. **Part 2, Refining the Process**
3. **Part 3, Fabricating an LPB-1 Circuit Board**
4. **Part 4, Building a Working Guitar Pedal**

No release dates have been set.

## Credits

Experiments and testing by Tony. Test coupon designed collaboratively by Tony and Scout (ChatGPT). Editorial direction by Scout. Draft and site preview by Claude (the Nerd).
