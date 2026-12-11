import unittest
import aincoin as a


class TestAinCoin(unittest.TestCase):
    def test_supply_cap(self):
        total = sum(a.block_reward(h) for h in range(a.HALVING_INTERVAL * 64))
        self.assertLessEqual(total, a.MAX_SUPPLY)
        self.assertGreater(total, a.MAX_SUPPLY - a.COIN)

    def test_fee_split_adds_up(self):
        miner, dev = a.split_reward(a.INITIAL_REWARD)
        self.assertEqual(miner + dev, a.INITIAL_REWARD)
        self.assertEqual(dev, a.INITIAL_REWARD * a.DEV_FEE_PERCENT // 100)

    def test_chain_valid_and_tamper_detected(self):
        c = a.Chain()
        for _ in range(3):
            c.add_block("miner")
        self.assertTrue(c.validate())
        c.blocks[1].miner = "thief"
        self.assertFalse(c.validate())


if __name__ == "__main__":
    unittest.main()
