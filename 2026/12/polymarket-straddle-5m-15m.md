---
tags: [projects, trading, rust, blog]
created: 2026-12-28T12:00
modified: 2026-12-28T12:00
place: Bangkok, Thailand
---

# A 5m/15m straddle bot for Polymarket

[TOC]

## A trade that can't lose

Polymarket has "up or down" markets for crypto: will BTC be higher at the end of the window than at the start?
There is a 5-minute version and a 15-minute version.
The price at the start of the window is the strike.

Every 15 minutes, the last 5m window and the 15m window close at the same moment.
Same asset, same closing price, but different strikes, because they opened at different times.

So buy two tokens:

- **up** on the market with the lower strike
- **down** on the market with the higher strike

| Closing price | Up (lower strike) | Down (higher strike) | Paid |
|---|---|---|---|
| Below both strikes | $0 | $1 | $1 |
| Between the strikes | $1 | $1 | $2 |
| Above both strikes | $1 | $0 | $1 |

At least one leg always pays.
If both cost 95c together, that is 5c per share before fees, and sometimes a whole extra dollar.

On paper, it can't lose. This is the story of the almost eight months spent finding out how it can.

## April: a small script

It started on April 19, 2026, as a Python script listening to two order books.
When the two asks added up to less than a dollar, it sent two fill-or-kill orders.

Small scripts don't stay small.
By the end of the month this one had Redis, a Flask dashboard, retries and pre-signed orders.

## May: the ghosts

Then trades began to disappear.

Polymarket matches orders off-chain and settles them on Polygon a few seconds later.
The API says "matched", the bot moves on, and then the transaction fails.
People call these ghost fills.

For most traders this is annoying. For a straddle it is worse: when one of the two legs disappears, what is left is a plain directional bet that nobody wanted.

Help seemed to be on the way. Polymarket's new exchange (V2) had gone live on April 28, and removed one known way to cancel a matched order.
Six days later the bot needed a ghost watcher anyway.
[A study of ghost fills](https://arxiv.org/html/2606.16852) also found that the upgrade did not reduce them.

The watcher checked every transaction on Polygon. If a leg was gone, there were two ways out:

- buy the missing leg again
- sell the leg that was filled

The bot took whichever was estimated to lose less, then stopped trading until the next window.

## July: the jackpot that paid zero

The whole strategy depends on knowing which strike is lower.
Get it backwards, and the table above turns upside down: between the strikes, both legs pay zero.

The strike was the Chainlink price at the exact start of the window, and prices came through a socket, about one per second.
Sometimes the socket skipped the one message that mattered.

Polymarket's own website shows the strike, so it has to come from somewhere. In May the bot switched to the undocumented API behind that page.
It turned out not to be precise either. Ten days later there was a commit called "back to chainlink".

On July 11, the HYPE markets looked like this:

| | Price |
|---|---|
| 15m strike | 67.0679 |
| 5m strike | 67.0307 |
| Close | 67.0595 |

The strikes were 0.06% apart, and the close landed right between them.
This is the jackpot, the rare case when both legs pay: 5m up and 15m down.

The bot was holding 15m up and 5m down. Both paid zero.

Nineteen minutes after that window closed, there was a new commit, "limit on distance": skip the trade unless the strikes are at least 0.1% apart.

The final solution came three days later. Keep listening to the socket, but trust a price only if its timestamp is exactly the start of the window.
So a strike is one of two things:

- **exact**: the message for that very second arrived
- **a range**: it did not, so there is only an estimated low and high

The range starts from the first price after the gap, and grows with every second missed:

```python
low = price - max_tick * seconds_missed
high = price + max_tick * seconds_missed
```

Here `max_tick` is the largest one-second move in the window.
The bot trades only if one strike is clearly below the other, even in the worst case. If the ranges overlap, there is no trade.

## Rust

The same day, July 14, a new line appeared at the top of the TODO: "Markets socket is not able to process fast enough!"
Python was falling behind the order book, and trading on an old book is worse than not trading.

So the bot was split in two:

- **pmhub** (Django): collects prices, decides on strikes and token pairs, stores results, redeems winnings, sends notifications
- **pmbot** (Rust): asks pmhub what to trade, trades one window, reports, exits

Slow and complicated things stayed in Python, where they are easy to change.
The Rust part only had to be fast and careful, and most of its rules came from earlier pain:

- **One thread per asset.** A crash in one does not stop the others.
- **Skip late data.** If a book update took more than 3 times the usual delay, apply it, but don't trade on it.
- **Cents, dollars and shares are different types.** Mixing them up is the cheapest way to lose money, so it does not compile.
- **Trust the chain.** An order moves from matched to mined to confirmed. If the socket is silent, ask Polygon directly.
- **When in doubt, stop.** If a matched leg is cancelled, stop for the window, ask the exchange what we actually hold, and sell the unpaired part.

## August: the rules change

The Rust bot had been trading for just over a week when Polymarket changed how the markets settle.
On August 7, a time-weighted average (TWAP) [replaced](https://docs.polymarket.com/changelog/predictions) the single price snapshot, for both the strike and the close.

It looked like a gift. One second is a small part of a 60-second average, so a skipped message suddenly mattered much less.

But something was off: the two markets did not use the same average.
The 5m markets used the last 30 seconds, and the 15m markets used the last 60.
The two legs no longer closed at the same price, and "at least one leg always pays" was no longer strictly true.

A week later, on August 14, Polymarket moved the 5m markets to 60 seconds too.

Then came the taker delay. An order that would match immediately is held for a moment first, and makers can use that moment to move their quotes.
The bot was always the taker, so it was always the one waiting, and the wait kept changing:

| From | Delay |
|---|---|
| Before August 17 | 250ms |
| August 17 | 50ms |
| September 4 | 150ms |
| December 18 (planned) | 100ms |

With a delay like this, being a few milliseconds faster matters less. What matters is whether the price is still there when the hold ends.

## Autumn: it works

After that, it mostly just worked.

The main bot bought 10 shares of each leg, about $10 per entry.
The median margin was mostly 2-3c per share, before fees, and the number of entries was growing.
Of its first 15 weeks, 13 were positive before fees. It never again lost both legs in a window with a recorded result, and a good part of the profit came from a few big double wins.

![Median margin per entry and completed entries per week](polymarket-margin-entries.svg)

There was time to try other things.

**Longer windows.** The same idea works for the 15m and 4h markets, but it was too rare to trade.
They close together only once every four hours. In three months the bot found something to buy 42 times, counting each asset separately.

**Betting on the double win.** If there is a real chance that both legs pay, the pair is worth more than a dollar.
In November a second version (v2) started running next to the main bot, on BTC and ETH only. It estimated that chance, and accepted a worse price when it was high enough.
This is no longer "can't lose": the plan is many small losses, paid for by an occasional double win.

The median v2 pair cost 2-4c *more* than a dollar.
Both legs won in about 7% of the windows it traded, against 6% for the main bot. That was not enough: it was not profitable.

## November: the cliff

The week of November 2 was the main bot's busiest: 447 entries.

The next week there were 81, in the same number of windows.
In three of the last four weeks, the median pair cost more than a dollar.

What happened? My best guess is competition, together with the taker delay.
The delay was not new: it had been 150ms since September. But a cheap pair has to survive the delay before anyone can buy it, and the more bots want it, the less often it does.

The margins had always been thin. Even in the good weeks, a typical entry left 2-3c per share, and fees had to come out of that.
Now most of those entries were gone too.

## December: the price of the price

Then the strike became a problem again.

The free socket with Chainlink prices was retired, and Polymarket's new one, PolyBolt, took its place.
Since November 30, it [requires](https://docs.polymarket.com/changelog/predictions) your own Chainlink API key for these prices.
The key is a paid subscription: $150 a month per stream, or $2500 a month for all the streams Polymarket uses.

What is left for free is Polymarket's own API. It returns the exact strike, so there is nothing to estimate anymore.
But it does so only 20-30 seconds after the window opens.
