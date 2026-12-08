---
title: How a Pedal Called Turd Polish Started an Electronics Addiction
short_title: How a Pedal Called Turd Polish Started an Electronics Addiction
seo_title: How a Pedal Called Turd Polish Started an Electronics Addiction
social_title: How a Pedal Called Turd Polish Started an Electronics Addiction
social_description: It all started with a picture on Instagram. A guitar pedal called Turd Polish, and the electronics education it cost me.
series: Down the Rabbit Hole
dek: It all started with a picture on Instagram.
summary: A guitar pedal called Turd Polish sent a broadcast engineer down a rabbit hole of circuit simulators, breadboards and a homemade electronics school.
feature_text: It all started with a picture on Instagram. A guitar pedal called Turd Polish, and the electronics education it cost me.
date: 2026-12-08
published_at: 2026-12-08T17:28:36-05:00
author: Bad Audio Guy
hero_layout: square
hero_image: assets/projects/turd-polisher/00-hero-turd-polish.webp
hero_small: assets/projects/turd-polisher/00-hero-turd-polish-800.webp
feature_image: assets/projects/turd-polisher/feature-turd-polish.webp
hero_alt: Tym Guitars Turd Polish pedal, an orange, cream and navy enclosure styled like a vintage boot polish tin, with two black knobs and two footswitches, resting on the body of a sunburst electric guitar beside its vibrato arm.
og_image: assets/projects/turd-polisher/og-turd-polisher.jpg
og_image_alt: The Tym Guitars Turd Polish pedal on a sunburst guitar, with the title How a Pedal Called Turd Polish Started an Electronics Addiction.
related:
  - Beyer Headsets: troubleshooting and a pocket tester | field-notes/beyer-headsets/
  - All features | projects/
---

*Photo courtesy of Tym Guitars. Used with permission.*

**[▶ Watch the companion video on YouTube](https://youtu.be/3zmo_o6CT4A)**

::: figure
image: projects/turd-polisher/06-video-thumbnail.webp
alt: Video thumbnail: the words Turd Polish started an electronics addiction beside the Tym Guitars Turd Polish pedal on a sunburst guitar.
caption: [Watch the video on YouTube](https://youtu.be/3zmo_o6CT4A). Thumbnail photo courtesy of Tym Guitars. Used with permission.
:::

It all started with a picture on Instagram.

I had no idea what it sounded like, what kind of effect it was or what it actually did.

Didn't matter.

It was called Turd Polish, and I wanted one.

Being a lifelong guitar player with a somewhat questionable sense of humor, I immediately started sending the picture to friends. I also started looking for one.

I wasn't searching for some elusive guitar tone. I just wanted a pedal called Turd Polish.

Little did I know what that stupid picture was about to cost me.

## The Original Turd Polish

The pedal was created by Tym at Tym Guitars in Australia. A little digging turned up a 2012 article by Guitarnerd, the designer responsible for its artwork.

Turd Polish was a limited-edition variation of the Tym Boost, with graphics inspired by vintage boot polish tins.

Finding information about it turned out to be considerably easier than finding one for sale.

While putting this article together, I decided to contact Tym and explain how one of his creations had sent a broadcast engineer in Indiana down an entirely unexpected rabbit hole.

His response was wonderful. He was surprised and honored that something he had created, particularly something so silly, could have inspired this whole adventure.

He also generously offered to let me use photographs of his work and sent along one of his favorites.

Tym shared an amusing story about giving a Turd Polish to a guitarist in a fairly large touring band. A couple of years later, he learned through other band members that the guitarist had been mildly offended.

Apparently, he thought Tym was trying to tell him something.

Now that's funny.

## That Damn Josh Scott

Somewhere around the same time, I discovered Josh Scott and the JHS Pedals YouTube channel.

I was also discovering what artificial intelligence could do.

That turned out to be a dangerous combination.

Josh's videos introduced me to the history of guitar pedals, the circuits inside them and the modifications people had been making to them for decades.

Meanwhile, my conversations with ChatGPT about guitar pedals eventually led to something I've been saying most of my life.

Hell, I can build that.

Of course, knowing how to build something and thinking you can build something are two entirely different things.

## From Polish to Stank

My idea was simple.

One big knob.

At one end, it would polish your guitar tone. As you turned the knob, it would gradually introduce more character until you reached what I affectionately call stank.

No menus. No complicated controls. Just one ridiculously large knob.

And so the Big Knob Polisher was born.

At first, our discussions revolved around microprocessors, digital audio and writing software to accomplish what I wanted.

But the more I watched Josh's videos, the more interested I became in the actual electronics inside these little boxes.

Why not build a pedal the old-fashioned way?

There was just one minor problem.

I needed to learn how.

## I've Always Been a Tinkerer

My career has taken me from the telephone company to television RF and eventually into mobile broadcast engineering.

I've spent a good portion of my life troubleshooting equipment, figuring out how things work and occasionally building something to solve a problem.

But there's a difference between knowing what something does and understanding why it does it.

I'd never really taken the time to learn the why.

I knew what resistors, capacitors, transistors and diodes were. I had a general understanding of what they did.

But why was that particular resistor there? Why was that capacitor a certain value? What would happen if I changed it? Why did one diode sound different from another in a clipping circuit?

Those were the questions I wanted to answer.

Apparently, Turd Polish was going to cost me considerably more than the price of a guitar pedal.

I was about to give myself an electronics education.

::: figure
image: projects/turd-polisher/03-electronics-bench.webp
alt: Worn wooden workbench with cabinets of small labeled drawers, a bench vise, stacked metal enclosures, a blue work mat with a breadboard, a handheld oscilloscope and multimeter, and test leads.
caption: The electronics bench, where all those questions get answered the hard way.
:::

## Taking the Workbench on the Road

One of the challenges with my job is that I'm rarely home.

It's a little difficult to drag an oscilloscope, a breadboard and a collection of electronic components through an airport.

I needed a way to continue learning while traveling.

We experimented with a few virtual breadboarding applications before discovering PedalSpice, a browser-based circuit simulator developed by Brian Wampler.

That was a game changer.

PedalSpice is specifically designed for guitar pedal experimentation. It allows you to build virtual circuits, change component values, examine their behavior and listen to the simulated results.

Suddenly, I had a workbench I could carry around on my laptop.

Whether I was sitting in a hotel room or enjoying a dark day between television shows, I could continue learning.

Of course, I couldn't leave well enough alone.

## Welcome to PedalSpice School

I wanted ChatGPT to create practical electronics lessons that I could actually work through inside PedalSpice.

We figured out the circuit file format used by PedalSpice so ChatGPT could generate downloadable circuits specifically for my electronics lessons.

Rather than starting with a blank screen every time, I could import a circuit into PedalSpice, run the simulation, take measurements, change components and hear what those changes did.

::: figure
image: projects/turd-polisher/01-pedalspice-lesson.webp
alt: PedalSpice circuit simulator showing a lesson circuit called Diode Distortion Class: a transistor gain stage feeding two clipping diodes and a volume control on a dark schematic grid, with a frequency response graph, a 100k knob set to 79 percent and a waveform display on the right.
caption: One of my lesson circuits, a diode distortion class, loaded in PedalSpice with its frequency response and simulated waveform.
:::

We weren't modifying Brian's software. We were using his existing simulator as the virtual laboratory for our own electronics curriculum.

What started as a few questions about guitar pedals eventually developed into my own little electronics school.

The process is simple:

Learn → Build → Predict → Measure → Experiment → Explain → Demonstrate.

We take one concept at a time.

I learn what a component does, build a circuit, predict what should happen and then measure what actually happens.

After that, I experiment with component values and try to explain the results in my own words.

If I don't understand something, we stay there until I do.

There's no classroom full of students, no deadline and no reason to pretend I understand something when I don't.

Interestingly enough, we'd already started developing our own electronics curriculum before I even realized Brian offered guitar pedal design courses.

Discovering PedalSpice gave us the practical tool we needed to take that education on the road.

My little school is an independent learning project, not an official Wampler course. Brian offers his own educational resources for anyone interested in learning guitar pedal electronics.

## From the Screen to the Workbench

Josh Scott's Short Circuit series introduced me to CopperSound Pedals and their approach to breadboarding guitar pedal circuits.

Watching Josh build circuits, swap components and demonstrate what those changes actually did was exactly the kind of electronics education I was looking for.

Naturally, that sent me down another rabbit hole.

CopperSound makes breadboarding equipment specifically designed for guitar pedal experimentation. Having the power and audio connections already taken care of allows me to concentrate on learning about the circuit itself.

::: figure
image: projects/turd-polisher/05-breadboard-platform.webp
alt: CopperSound breadboarding platform: a black panel marked DIY across the top, with an audio jack at each end, a bypass switch and a power connector, and a long white breadboard below with red and black jumper wires.
caption: The CopperSound breadboarding platform: power and audio already handled, so the circuit gets all the attention.
:::

Between their equipment, instructional videos and DIY resources, CopperSound has earned a place in the Bad Audio Lab.

Now I have a way to experiment with circuits using PedalSpice while I'm on the road and a dedicated breadboarding system waiting for me when I get home.

The virtual workbench and the real workbench complement each other.

And once again, watching Josh Scott on YouTube ended up costing me money.

I'm beginning to see a pattern here.

## Bringing It Back to the Truck

One of the unexpected benefits of this entire adventure is that what I'm learning is beginning to find its way into my day job.

The pocket headset tester, the triax cable tester and several other ideas I'm working on for television production are benefiting from my growing understanding of electronics.

::: figure
image: projects/turd-polisher/02-pocket-headset-tester.webp
alt: Black 3D-printed pocket headset tester on a blue work mat, with an XLR connector on one end, a round metal button and three small holes on top. Labeled parts drawers and a handheld oscilloscope and multimeter are behind it.
caption: The pocket headset tester, one of the television production tools benefiting from the electronics education.
:::

I'm still learning. I have a long way to go.

But I'm beginning to ask better questions, understand more of the circuits I'm working with and recognize why certain components are there.

Who would have thought that a guitar pedal called Turd Polish would have anything to do with making me a better broadcast engineer?

## A Few People to Blame

There are four contributors to this adventure who deserve some recognition.

Tym at Tym Guitars, for creating a pedal with a name I simply couldn't resist, and for being generous enough to share his photographs and a little of its history.

Josh Scott and JHS Pedals, for making the history, design and electronics behind guitar pedals so entertaining and approachable.

Brian Wampler, for creating PedalSpice and giving me a virtual workbench that travels wherever my job takes me.

CopperSound Pedals, for making the transition from computer simulations to real-world pedal experimentation a little easier.

None of these folks set out to give me an electronics education, but here we are.

Thanks, gentlemen.

My wife and my bank account may feel differently.

## Still Looking for a Turd Polish

The funny thing about this entire adventure is that I still don't own a Turd Polish.

I've accumulated electronic components, test equipment, a dedicated electronics workbench and my own little electronics school.

I'm developing a guitar pedal and building test equipment for the television industry.

All because of a picture I saw on Instagram.

In my reply to Tym, I added a little postscript letting him know that if he ever builds another Turd Polish, I'd be interested in buying one.

After all, that's what I wanted in the first place.

Some rabbit holes are deeper than others.

## Resources and Acknowledgments

- [Watch the companion video on YouTube](https://youtu.be/3zmo_o6CT4A)
- [Tym Guitars](https://tymguitars.com.au/)
- [Guitarnerd — Original Turd Polish artwork and history](https://guitarnerd.com.au/2012/07/guitarnerd-designworx-update/)
- [JHS Pedals — YouTube](https://www.youtube.com/@jhspedals)
- [Brian Wampler's PedalSpice](https://pedalspice.com/)
- [Guitar Pedal Courses](https://www.guitarpedalcourse.com/)
- [CopperSound Pedals](https://www.coppersoundpedals.com/)
