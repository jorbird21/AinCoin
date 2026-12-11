# AinCoin

A small, educational SHA-256 proof-of-work blockchain written in Python.
It exists to show how mining, supply caps, halving, and difficulty retargeting work.

## What this is
- A single-file demo you can read in ten minutes and run on your own computer
- A learning project and a starting point for experiments

## What this is NOT
- Not a live network. There is no peer-to-peer networking, no wallets, and no signed transactions yet
- Not an investment, and not for sale. Nobody should buy, sell, or trade AinCoin expecting profit
- Not tradable anywhere. There are no exchanges and no market value
- Not production software. Do not use it to store or move anything of real value

## The rules (all visible in `aincoin.py`)
| Setting | Value |
|---|---|
| Hashing | Double SHA-256 |
| Max supply | 500,000 AIN |
| Block reward | 50 AIN, halving every 5,000 blocks |
| Divisibility | 8 decimals |
| Difficulty | Retargets automatically every 10 blocks (demo speed) |
| Creator fee | 5% of each block reward goes to the development address. The miner gets 95%. The fee comes out of the reward, so the 500,000 cap does not change |

The creator fee is part of the protocol and is disclosed here on purpose.
If you disagree with it, change `DEV_FEE_PERCENT` in the code and run your own version.

## Run it
```bash
python3 aincoin.py          # mines 25 blocks and prints balances
python3 -m unittest -v      # runs the tests
```
Requires Python 3.8+ and nothing else.

## Roadmap ideas
- Signed transactions and simple wallets
- Peer-to-peer networking
- Porting the rules into a Bitcoin Core fork

## Disclaimer
This is hobby software provided as is, with no warranty. Nothing here is financial,
legal, or tax advice.

## License
MIT. See `LICENSE`.
