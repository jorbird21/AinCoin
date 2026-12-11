"""
AinCoin: a tiny SHA-256 proof-of-work blockchain.
- Double SHA-256 hashing (like Bitcoin)
- 500,000 coin max supply: 50 coin reward, halving every 5,000 blocks
- Difficulty retargets automatically so blocks stay near TARGET_SPACING
- Disclosed creator fee: DEV_FEE_PERCENT of every block reward goes to DEV_ADDRESS,
  the rest to the miner. The fee comes out of the existing reward, so the
  500,000 total supply cap does not change. Publish this rule in your README.
Educational demo: single node, no networking, no transactions beyond coinbase.
"""
import hashlib, json, time

COIN = 10**8                  # 8 decimals, like Bitcoin
INITIAL_REWARD = 50 * COIN
HALVING_INTERVAL = 5_000      # 50 * 5000 * 2 = 500,000 coins total
MAX_SUPPLY = 500_000 * COIN

DEV_FEE_PERCENT = 5           # transparent creator fee, taken from each block reward
DEV_ADDRESS = "ain_dev_fund"  # replace with your real address

TARGET_SPACING = 2            # seconds per block (demo speed; use 600 for Bitcoin-like)
RETARGET_INTERVAL = 10        # blocks between difficulty adjustments
INITIAL_BITS = 16             # required leading zero bits at launch


def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def split_reward(reward: int):
    dev = reward * DEV_FEE_PERCENT // 100
    return reward - dev, dev      # (miner share, dev share)


def block_reward(height: int) -> int:
    halvings = height // HALVING_INTERVAL
    return 0 if halvings >= 64 else INITIAL_REWARD >> halvings


class Block:
    def __init__(self, height, prev_hash, timestamp, bits, miner, nonce=0):
        self.height, self.prev_hash, self.timestamp = height, prev_hash, timestamp
        self.bits, self.miner, self.nonce = bits, miner, nonce
        self.reward = block_reward(height)

    def header(self) -> bytes:
        return json.dumps([self.height, self.prev_hash, self.timestamp, self.bits,
                           self.miner, self.reward, self.nonce]).encode()

    def hash(self) -> str:
        return sha256d(self.header()).hex()

    def meets_target(self) -> bool:
        # hash as a 256-bit number must be below 2^(256 - bits)
        return int(self.hash(), 16) < (1 << (256 - self.bits))


class Chain:
    def __init__(self):
        genesis = Block(0, "0" * 64, 1_700_000_000, INITIAL_BITS, "genesis")
        self.mine(genesis)
        self.blocks = [genesis]

    @staticmethod
    def mine(block: Block):
        while not block.meets_target():
            block.nonce += 1

    def next_bits(self) -> int:
        h = len(self.blocks)
        last = self.blocks[-1]
        if h % RETARGET_INTERVAL != 0:
            return last.bits
        first = self.blocks[h - RETARGET_INTERVAL]
        actual = max(1, last.timestamp - first.timestamp)
        expected = TARGET_SPACING * (RETARGET_INTERVAL - 1)
        bits = last.bits
        if actual < expected / 2:
            bits += 1          # too fast -> harder (clamped to 1 bit per step)
        elif actual > expected * 2:
            bits -= 1          # too slow -> easier
        return max(1, bits)

    def add_block(self, miner: str) -> Block:
        prev = self.blocks[-1]
        b = Block(len(self.blocks), prev.hash(), int(time.time()),
                  self.next_bits(), miner)
        self.mine(b)
        self.blocks.append(b)
        return b

    def balances(self) -> dict:
        bal = {}
        for b in self.blocks:
            if b.height == 0:
                continue
            miner_cut, dev_cut = split_reward(b.reward)
            bal[b.miner] = bal.get(b.miner, 0) + miner_cut
            bal[DEV_ADDRESS] = bal.get(DEV_ADDRESS, 0) + dev_cut
        return bal

    def supply(self) -> int:
        return sum(b.reward for b in self.blocks if b.height > 0)

    def validate(self) -> bool:
        for i in range(1, len(self.blocks)):
            b, p = self.blocks[i], self.blocks[i - 1]
            if b.prev_hash != p.hash() or not b.meets_target():
                return False
            if b.reward != block_reward(b.height):
                return False
        return self.supply() <= MAX_SUPPLY


if __name__ == "__main__":
    print("AinCoin (AIN) demo\n")
    chain = Chain()
    for _ in range(25):
        b = chain.add_block("ain_address")
        print(f"block {b.height:3d}  bits={b.bits}  hash={b.hash()[:20]}...")
    print(f"\nvalid chain: {chain.validate()}")
    print(f"supply so far: {chain.supply() / COIN} / {MAX_SUPPLY / COIN}")
    for addr, amt in chain.balances().items():
        print(f"  {addr}: {amt / COIN}")
    total = sum(block_reward(h) for h in range(HALVING_INTERVAL * 64))
    print(f"lifetime supply at full emission: {total / COIN:,.4f}")
