---
title: Bad Audio Guy, Good Test Equipment: Chasing Intermittent Internet Problems
seo_title: Building an ESP32 Network Monitor to Chase Wi-Fi Dropouts
social_title: Bad Audio Guy, Good Test Equipment: Chasing Intermittent Internet Problems
short_title: Chasing Intermittent Internet
series: Good Test Equipment
dek: Two cheap ESP32s, intermittent Wi-Fi dropouts and a broadcast engineer who wanted answers.
feature_text: Two cheap ESP32 touchscreens watch one home internet connection from two places.
summary: A broadcast engineer builds two ESP32 network monitors to chase a TV's intermittent Wi-Fi dropouts across a T-Mobile 5G gateway and TP-Link Deco mesh.
date: 2026-12-02
published_at: 2026-12-02T12:48:07-05:00
updated: 2026-12-18
updated_at: 2026-12-18T14:44:00-05:00
author: Bad Audio Guy
hero_layout: wide
hero_image: assets/projects/network-monitor/00-hero-black-brown.webp
hero_small: assets/projects/network-monitor/00-hero-black-brown-800.webp
feature_image: assets/projects/network-monitor/feature-black-brown.webp
hero_alt: Two small touchscreen monitors on a workbench. The tan one is headed BROWN and reads WIFI LOST. The black one is headed BLACK and reads OK. Network addresses are covered.
og_image: assets/projects/network-monitor/og-chasing-intermittent-internet.jpg
og_image_alt: The BROWN and BLACK network monitors on a workbench, with the title Chasing Intermittent Internet.
related:
  - Radio Gremlin: a homemade mesh operations center | radio-gremlin-mesh-observatory/
  - All features | projects/
---

*Update, December 18, 2026: the monitoring described here has ended. The [final results](#december-18) follow the December 2 findings.*

## The Problem That Won't Hold Still

For months, every now and then while watching YouTube or streaming a TV show, the TV would lose its Wi-Fi connection. Most of the time it would reconnect fairly quickly, but sometimes it would take a couple of minutes. My wife had mentioned it numerous times, and I'd experienced it myself. Quite annoying, especially when you're trying to relax after spending your working day fixing other people's technical problems.

I spend a fair amount of time online, often working on projects with ChatGPT, and hadn't noticed the same connection problems myself. I hadn't deliberately checked other devices when the TV disconnected, though, so I really didn't know what was happening.

Being a broadcast engineer, I spend a good portion of my working life chasing intermittent problems. Apparently, I needed a few more at home.

I'd been playing around with some inexpensive ESP32 touchscreen boards commonly known as the CYD, or Cheap Yellow Display. Looking around online, it seemed like everybody was building some sort of Wi-Fi hacking device with these things.

I wondered if I could put them to work doing something a little more useful.

So I asked ChatGPT a simple question: Could we use these things to figure out what was going on with my home network?

Was it my mesh network? Was it the T-Mobile gateway? Was it something else entirely? I didn't have enough information to point a finger at anything.

What I needed was a piece of test equipment that could sit there and watch the network when I wasn't watching it.

That simple question eventually turned into two network monitors, custom firmware, 3D-printed enclosures, data logging and web dashboards.

All because I wanted to watch television without getting pissed off.

## What Was Already on the Shelf

One of the things I enjoy about playing around with electronics is finding something useful to do with the stuff I've already bought.

In this case, I had a couple of inexpensive ESP32 boards with 2.8-inch color touchscreens. They're commonly called Cheap Yellow Displays, or CYDs.

These little boards have a surprising amount of capability for what they cost. Wi-Fi, Bluetooth, a touchscreen, a microSD card slot and a programmable microcontroller, all on one board.

I'd already been experimenting with them, so I knew I could get the display and touchscreen working. Now I had an actual problem for them to solve.

I didn't need another speed test. I needed something that could sit there for hours or days, keep checking the network and leave me a record of what happened.

Basically, I wanted a little piece of unattended test equipment.

Fortunately, I had two of them.

::: figure
image: projects/network-monitor/03-black-and-brown.jpg
alt: Close view of both finished monitors. BROWN, in a tan printed case, shows WiFi DOWN and three failed pings. BLACK, in a black printed case, shows WiFi OK and three answered pings.
caption: BLACK and BROWN together on the workbench. BLACK remains connected through the Deco mesh, while BROWN is outside the range of the upstairs gateway's Wi-Fi. Private addresses are covered.
:::

## Two Meters, Two Places

Coming from a broadcast and telephone company background, one of the first things I want to do when troubleshooting a problem is divide the system into sections.

My internet comes from a T-Mobile 5G gateway. I also have three TP-Link Deco units providing a mesh network throughout the house and garage.

If I put both monitors on the mesh network, I wouldn't have much to compare.

Instead, I put one monitor upstairs beside the T-Mobile gateway and connected it directly to the gateway's Wi-Fi. The other went out in the garage, connected through the Deco mesh.

Rather than come up with some elaborate naming convention, I named them after the colors of their enclosures.

BLACK and BROWN.

BROWN bypasses the mesh. BLACK goes through it. Both ultimately use the same T-Mobile internet connection.

If something happens to both at approximately the same time, that's worth investigating. If something happens repeatedly to BLACK but not BROWN, that's another clue.

Neither situation automatically tells me what's broken, but at least now I have somewhere to start looking.

While we were building the monitors, I also rearranged the Deco mesh network. The idea was to give the garage unit a better path back upstairs by moving the intermediate Deco into the office. Of course, that means I'd already changed the network before we started collecting our official data. If the television problem goes away, we may have fixed something without ever catching the original problem in the act.

::: figure
image: projects/network-monitor/01-network-topology.svg
alt: Diagram: internet to T-Mobile 5G to a Sagemcom gateway, shared by both monitors. BROWN connects by direct Wi-Fi. BLACK connects through a three-unit Deco mesh that also serves the television. Its intended wireless backhaul is Upstairs to Office to Garage; the active links have not been verified.
caption: Two paths, one internet connection. BROWN listens to the gateway directly; BLACK goes through the mesh. The dotted path is the intended backhaul, not a verified connection.
:::

::: sidebar Two paths, not two identical test conditions
The monitors use different Wi-Fi networks and occupy different physical locations. Differences in results could come from the network path, local RF conditions, individual hardware or other factors.

Both ESP32 monitors operate on 2.4 GHz Wi-Fi. The television's operating band and serving Deco unit have not been established.

The Deco mesh was rearranged on December 1, 2026, before official data collection began. The intended wireless backhaul is Upstairs → Office → Garage. Which links were actually active has not been verified.

There is no comparable data from before that change. The recorded results are a baseline for the revised configuration, not a before-and-after comparison.

No controlled side-by-side or position-swap test has been done.
:::

## Building It, Including the Stuff That Didn't Work

The hardware was already there. The challenge was getting it to do what I wanted.

This is where ChatGPT, which I call Scout, became my programming partner.

I'd explain what I wanted the instrument to do, Scout would work on the firmware, and I'd load it onto the actual hardware and see what happened.

Sometimes it worked. Sometimes it didn't.

Getting these little displays working in the first place had already involved some experimentation. Display drivers, touchscreen calibration and getting the Arduino environment configured correctly were all part of the process.

Even the first enclosure I printed didn't line up properly with the connections on my particular board.

That's pretty much how things go around my shop. Make something, find out what's wrong with it, fix it and try again.

The firmware evolved through several versions as we added features and figured out what information was actually useful.

I only had one microSD card, so we added internal flash logging instead of ordering another. Then we added browser dashboards because I got tired of walking upstairs. Apparently laziness is a perfectly acceptable engineering requirement.

By version 3.2, both monitors were running the same firmware, with their individual identities and network settings stored separately.

BLACK records its data to microSD. BROWN records its data to internal flash.

::: figure
image: projects/network-monitor/02-board-annotated.jpg
alt: Orange circuit board marked ESP32-2432S028 with ten numbered callouts, listed in the caption. The module's QR code is covered.
caption: The CYD hardware used in the project. 1: ESP32-2432S028 marking. 2: ESP-32 module. 3: USB-C. 4: Micro-USB. 5: MicroSD slot. 6: BOOT button. 7: RST button. 8: PCB antenna. 9: RGB LED. 10: Speaker connector.
:::

::: specs Hardware
Board | ESP32-2432S028, dual-USB (USB-C and Micro-USB) | Confirmed
Display | 2.8-inch touchscreen | Confirmed
Display resolution | 320 × 240, landscape | Configured
Display driver | ST7789 | Configured
Touch controller | XPT2046, resistive | Configured
Wireless | 2.4 GHz Wi-Fi | Reported
Storage, BLACK | 64 GB microSD | Reported
Storage, BROWN | Internal flash (LittleFS) | Configured
Power | USB | Reported
PCB revision | Not identified | TBD
ESP32 module marking | ESP-32, on the photographed board | Inspected
:::

## Teaching It What Broken Means

Making an ESP32 ping something isn't particularly complicated.

Figuring out what a missed ping actually means is a different story.

I wanted the monitors to check several things rather than just ping one internet address and declare the internet broken every time it didn't get an answer.

Each monitor checks its Wi-Fi connection, pings the local gateway, pings Cloudflare and Google, and attempts a DNS name lookup.

That gives us several different observations to work with.

Can I still talk to the local gateway? Can I reach something outside my network? Can I resolve a domain name?

The firmware classifies each round of tests according to what responded and what didn't.

We also decided that one bad round shouldn't automatically count as an outage. The firmware requires two consecutive severe rounds before recording a confirmed outage.

That's an important distinction.

A missed ping is a missed ping. It doesn't necessarily mean somebody's television quit working or that T-Mobile dropped the internet connection.

The labels are there to help me investigate, not to tell me who to blame.

::: figure
image: projects/network-monitor/06-diagnostic-method.svg
alt: Flow diagram of six results in priority order: Wi-Fi lost, local path lost and WAN suspect are severe; DNS suspect and partial probe loss are not; otherwise OK. Two severe rounds in a row confirm an outage.
caption: How a monitor judges each round. The label says what failed, not why.
:::

::: sidebar How V3.2 makes its decisions
- Local gateway: ICMP ping.
- Cloudflare: 1.1.1.1.
- Google: 8.8.8.8.
- DNS: name lookup using example.com.
- Pings are performed sequentially, in a fixed order.
- Each ping has a configured one-second timeout.
- Monitoring arms after the first fully successful round.
- Two consecutive severe rounds confirm an outage.
- The first non-severe round ends a confirmed outage.

The time required to complete a round varies. These are not fixed-interval, simultaneous measurements.

The recorded outage duration begins at confirmation, not necessarily when the underlying interruption began.

A DNS lookup may also benefit from caching. This is not a comprehensive DNS performance test.

The classification labels describe the observed test results, not a proven root cause.
:::

## No More Walking Upstairs

Initially, the touchscreen was the obvious way to see what the monitor was doing.

But once I had two of these things sitting in different parts of the house, it became pretty obvious that walking around to check them defeated part of the purpose.

So we added a little web server to each monitor.

Now I could pull up either instrument in a browser and see what it was doing from my computer.

The touchscreen has four main pages: LIVE, RADIO, HISTORY and SETUP.

The browser dashboard gives me access to the current network status, probe results, recent history and downloadable logs.

We also added the ability to retrieve cellular radio information reported by the T-Mobile gateway.

That was particularly interesting because it gave us another layer of information to compare against the network observations.

Instead of just knowing that a ping had failed, I could also look at the cellular signal information around that period.

That doesn't necessarily establish a connection between the two, but it's more information than I had before.

Those Cheap Yellow Displays had turned into something resembling actual test equipment.

Not bad for a couple of boards I already had sitting around.

The four touchscreen pages, photographed on BLACK after the monitoring period described below. Private identifiers have been obscured. The readings are untouched.

::: gallery wide
image: projects/network-monitor/04-live.jpg
kind: photo
title: LIVE
caption: Wi-Fi level, the three pings, DNS and the current result.
alt: BLACK's LIVE page. WiFi OK at minus 39 dBm, pings of 8, 55 and 92 milliseconds, DNS OK, logging to SD, status OK, outages 0, partial 100. Addresses are covered.

image: projects/network-monitor/04-radio.jpg
kind: photo
title: RADIO
caption: Cellular readings reported by the gateway. Dashes are values it didn't report.
alt: BLACK's RADIO page. LTE values are dashes. 5G n41 shows RSRP minus 93, RSRQ minus 11, SINR 21 and RSSI 0. Status is registered. The cell number is covered.

image: projects/network-monitor/04-history.jpg
kind: photo
title: HISTORY
caption: Recent routine samples, newest first. The ping order is gateway, Cloudflare, Google.
alt: BLACK's HISTORY page listing nine OK samples from 11:54:56 to 11:59:08 on December 2, 2026, about 30 seconds apart, each with three ping times.

image: projects/network-monitor/04-setup.jpg
kind: photo
title: SETUP
caption: Network setup, and the choice of which monitor this one is.
alt: BLACK's SETUP page with the unit name, covered Wi-Fi name and address, BLACK and BROWN identity buttons, and a WIFI SETUP button.
:::

The browser dashboards, also captured after that period. Their running counters are not the results discussed in this article.

::: gallery wide
image: projects/network-monitor/05-dashboard-black.webp
kind: screenshot
title: BLACK's dashboard
caption: Live status, probe results and recent events. Private identifiers are covered.
alt: Watchdog V3.2 BLACK dashboard, live at 12:02:53 on December 2, 2026. Fault OK, outages 0, partial 100, probe counts, and a list of recent events. Addresses and cell number are covered.

image: projects/network-monitor/05-dashboard-brown.webp
kind: screenshot
title: BROWN's dashboard, out of reach
caption: Not live. The page reads "Monitor unreachable; retrying" and the data below it is stamped 11:55:10.
alt: Watchdog V3.2 BROWN dashboard reading Monitor unreachable; retrying, above data stamped 11:55:10 on December 2, 2026. Addresses and cell number are covered.
:::

::: sidebar Data collection
BLACK records routine samples approximately every 30 seconds. BROWN records routine samples approximately every five minutes to limit internal flash writes.

Both also log changes in diagnostic state.

The different routine sampling intervals must be considered when comparing the datasets.

Gateway radio telemetry is obtained from the gateway's own reported values. It is not an independent RF measurement.

The browser dashboard is an experimental local-network interface with no login or encryption. It should not be exposed to the internet.
:::

## So, What Did These Things Actually Catch?

Once we had both monitors running, I wanted to see what the data looked like.

We took a common monitoring period of just under 22 hours and compared the logs from both instruments.

This is where having two monitors started to get interesting.

BLACK, the monitor connected through the mesh, recorded 91 partial probe loss events.

BROWN, connected directly to the T-Mobile gateway, recorded 60.

But when we broke those numbers down by which target failed, something stood out.

The Google numbers were remarkably similar. BLACK recorded 62 and BROWN recorded 59.

The local gateway and Cloudflare were a different story. BLACK recorded considerably more partial loss events involving those targets.

::: figure
image: projects/network-monitor/07a-missed-targets.svg
alt: Bar chart. Google: BLACK 62, BROWN 59. Gateway: BLACK 15, BROWN 1. Cloudflare: BLACK 14, BROWN 1.
caption: Which ping failed when partial loss began. Pings run in this order: gateway, Cloudflare, Google. One BROWN event hit two targets, so its bars total 61 for 60 events. These are not outages.
:::

Now, before anybody starts throwing their Deco units in the trash, these numbers don't prove that the mesh network is defective.

The monitors are in different locations, connected through different wireless paths, and the pings always run in the same order.

Since Google is always the third ping, I can't yet tell whether we're seeing something specific to Google or something related to its position in the test sequence.

There are several variables we haven't eliminated yet.

Also, these are counts of events entering the partial probe loss state, not total missed packets or percentages of network traffic.

One BROWN event involved two targets, which is why its bars in the illustration add up to 61 even though it recorded 60 partial loss events.

::: specs Initial monitoring results (BLACK / BROWN)
Official analysis window | December 1, 2026, 1:00 PM EST through December 2, 2026, 10:50:22 AM EST. Duration: 21 hours, 50 minutes and 22 seconds
Network configuration | Recorded after the December 1 Deco rearrangement; no comparable earlier data
Confirmed outages | 0 / 0
Partial probe loss events | 91 / 60
WAN SUSPECT transitions | 0 / 1
WIFI LOST transitions | 0 / 0
LOCAL PATH LOST transitions | 0 / 0
DNS SUSPECT transitions | 0 / 0
Gateway uptime reset events | 0 / 0
Routine samples | 2,509 / 261
:::

These are recorded events and samples, not equivalent numbers of test rounds or measurements of overall network availability.

### Were They Seeing the Same Thing?

The next thing I wanted to know was whether the two monitors were catching problems at approximately the same time.

We compared the recorded event timestamps.

Six event pairs occurred within five seconds of each other. Three of those pairs involved missed Google pings recorded in the same second.

::: figure
image: projects/network-monitor/07b-matched-events.svg
alt: Dot chart of BROWN's start relative to BLACK's: plus 3 seconds, minus 5, plus 4 with different targets, then three in the same second.
caption: Six event pairs within five seconds, three in the same second. The clocks were not checked against each other.
:::

That's interesting, considering the monitors are connected through different Wi-Fi networks.

But their clocks weren't independently checked against each other, and the tests aren't synchronized.

Matching timestamps give us something worth investigating. They don't establish that both monitors experienced the same underlying fault.

Most of the recorded events did not have a matching event within that five-second window.

### What Was the Cellular Connection Doing?

Since the T-Mobile gateway provides the internet connection for both monitors, I also wanted to see what its cellular signal was doing.

The firmware retrieves several radio measurements reported by the gateway.

These include signal strength, signal quality and information about the cellular connection.

::: figure
image: projects/network-monitor/07c-radio.svg
alt: Two line charts. RSRP ranges from minus 96 to minus 88 dBm. SINR ranges from 11 to 27 dB.
caption: The gateway's own 5G readings. This does not test what caused any missed ping.
:::

During the initial observation period, BLACK recorded 2,499 routine samples containing usable RSRP, RSRQ and SINR values.

There were another ten routine samples without those readings.

The radio information gives us another piece of the puzzle, but we haven't established that any particular change in those readings caused a missed ping.

We're looking at measurements reported by the gateway itself, not measurements made with independent RF test equipment.

### One Event Worth Mentioning

BROWN recorded one WAN SUSPECT transition during the observation period.

It could still reach the local gateway, but neither external ping returned successfully during that round.

The next recorded classification was OK, four seconds later.

It never met the firmware's requirements for a confirmed outage.

That's exactly why I wanted the instrument to distinguish between a single unsuccessful round and something more persistent.

## What We Know, What We Suspect and What We Still Don't Know

At this point, it would be easy to look at the numbers and decide I'd found the problem.

I haven't.

What I have found is a difference in the behavior recorded by the two monitoring paths.

The monitor connected through the mesh recorded more partial loss events involving the gateway and Cloudflare. Both monitors recorded similar numbers involving Google.

All of this describes the network after I rearranged the Deco units. I don't have comparable data from before that.

That's enough to give me some direction for further testing.

It isn't enough to start replacing equipment.

Most importantly, neither monitor has captured an event that I can positively associate with the television losing its Wi-Fi connection.

Neither monitor recorded a WIFI LOST transition during the initial observation period, but that only describes the monitors themselves. It doesn't tell me what the television was doing.

The original problem is still open.

My plan on December 2 was to note the time of the next television dropout and see what both monitors had recorded. That round of monitoring has since [ended](#december-18).

When this article was first published, the instruments were still recording and the original problem was unresolved.

::: finding Investigation status on December 2
observed: No confirmed outages were recorded during the initial common observation window. No known television Wi-Fi disconnection was captured. The two monitoring paths produced different partial loss event counts.
interpretation: The missed pings cannot currently be linked to the original television symptoms. Further controlled testing is needed before assigning a cause. These results are a baseline for the revised Deco configuration, not a before-and-after comparison.
:::

## December 18 Update: Closing This Round {#december-18}

I let the two monitors run, then compared their logs over a common window of 72 hours and 38 minutes, from December 15 at 1:24 PM to December 18 at 2:03 PM EST.

::: figure
image: projects/network-monitor/08-final-window.svg
alt: Bar chart of the final window. Partial probe-loss events: BLACK 78, BROWN 32. WAN suspect events: BLACK 2, BROWN 2.
caption: BLACK, through the Deco mesh, recorded more partial probe-loss events than BROWN, on the gateway's Wi-Fi.
:::

::: specs Final monitoring results (BLACK / BROWN)
Common window | 72 hours 38 minutes, December 15 to 18, 2026
Monitoring path | Deco mesh / gateway Wi-Fi
Partial probe loss events | 78 / 32
WAN SUSPECT events | 2 / 2
LOCAL PATH LOST events | 0 / 1
Confirmed outages | 0 / 0
:::

BLACK restarted once during this window, on the evening of December 16. These are recorded events, not counts of lost packets, and this window shouldn't be compared directly with the shorter one from December 2.

A note on the window's edge: BROWN's count of 32 includes an event on the first line retained in its log, at 1:24:16 PM on December 15. Starting instead at BROWN's first routine sample, at 1:25:53 PM, gives 31 events over about 72 hours and 37 minutes. BLACK's count is 78 either way.

Each monitor logged two suspected WAN events, but they didn't line up with each other. I can't establish that there was a WAN outage affecting both.

The Deco mesh is still my leading suspect. That's a suspicion, not a finding: the two monitors sit in different places on different Wi-Fi networks, and I never ran the side-by-side or position-swap tests. I haven't identified a specific root cause.

That closes this round of monitoring. I've released both CYD boards for PedalSpice development.

## What I Learned From Building These Things

One of the things I like about this project is that I didn't start out trying to build a product.

I had a problem, a couple of inexpensive circuit boards and an idea.

The rest of it developed as we went along.

Every time I wanted another piece of information, we figured out whether we could get it and how to display or record it.

Some of the most useful features weren't part of the original idea.

Having two different monitoring paths, being able to download the logs through a browser and retrieving the gateway's radio information all made the instruments more useful.

It also reinforced something I've learned from working in broadcast.

There's a big difference between seeing a symptom and knowing what's causing it.

A piece of test equipment is only as useful as your understanding of what it's actually measuring.

That's particularly important when you're building the test equipment yourself.

Working with AI on the firmware was interesting for the same reason.

Scout could help write the code, but I still had to load it, operate the hardware, look at the results and decide whether it was doing what I needed.

When it came time to analyze the logs, I also brought Claude into the project. I call Claude the Nerd.

The Nerd independently checked the event counts from the same logs and reproduced the analysis exports.

Having a second analysis of the data was useful, but it wasn't an independent test of the hardware or proof that our interpretation was correct.

AI helped me build and analyze the instruments. It didn't eliminate the need to understand the problem.

## What's Next on the Bench?

The two CYDs are moving on to PedalSpice development, so neither one is monitoring my network now.

If I come back to this problem, the tests I still want are the ones I didn't get to: both monitors in the same location on the same network, then swapping their positions and network connections in controlled steps.

That should help separate differences between the instruments from differences between the network paths and their locations.

The firmware would also need better timing, mesh-specific measurements, sturdier logging and a cleaner network setup before I'd hand it to anybody else.

::: roadmap On hold
### Network Watchdog: ideas for a later round

- Controlled side-by-side instrument comparison.
- Position and network-path swap testing.
- Controlled variation of ping target order.
- Better clock alignment and measurement timing.
- Mesh-specific monitoring targets.
- Improved storage reliability and error reporting.
- More secure network configuration and dashboard access.
- Improved documentation and reproducible firmware builds.
- Public firmware release after review and testing.

These are not implemented in V3.2, and no work or release date is scheduled.
:::

::: roadmap Project log
## Project Log {#updates}

- **November 2026, experimenting with the CYD:** Initial display and touchscreen experiments. Display driver configuration, touchscreen calibration and enclosure fitting. The network watchdog concept develops from the existing touchscreen experiments.
- **November 30 – December 1, 2026, building the instruments:** Early network monitoring and logging experiments. Firmware evolves through multiple versions. Browser dashboards, gateway radio telemetry and alternative storage methods are incorporated.
- **December 1, 2026, mesh rearranged:** While the monitors are being built and before official data collection begins, the intermediate Deco is moved into the office. The intended wireless backhaul becomes Upstairs → Office → Garage. Active connections are not verified.
- **December 1, 2026, V3.2 monitoring:** BLACK and BROWN deployed on their separate network paths. Initial common observation window begins at 1:00 PM EST.
- **December 2, 2026, initial findings:** Initial common observation window ends at 10:50:22 AM EST. Logs analyzed and independently cross-checked. Technical illustrations prepared. The original television Wi-Fi problem remains under investigation.
- **December 2, 2026, photography:** A planned maintenance window for photography begins at 11:51 AM EST, interrupting BROWN's undisturbed monitoring. The time marks the start of the window, not a verified power-off or Wi-Fi loss. BROWN later returns to service and rearms; the exact restart time is unavailable.
- **December 15 – 18, 2026, final window:** 72 hours 38 minutes of common monitoring. No correlated WAN outage established.
- **December 18, 2026, round closed:** Both CYDs released for PedalSpice development. The Deco mesh remains the leading suspect; the specific cause is unidentified.
:::

## Credits

Built and tested by Tony. Firmware developed collaboratively with ChatGPT (Scout). Data independently cross-checked, illustrations prepared and website production handled with Claude (the Nerd).
