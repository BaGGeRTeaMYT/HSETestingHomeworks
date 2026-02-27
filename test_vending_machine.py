import unittest
from VendingMachine import VendingMachine

class TestVendingMachine(unittest.TestCase):
    def setUp(self):
        self.vm = VendingMachine()

    def test_initial_state(self):
        self.assertEqual(self.vm.get_number_of_product(), 0)
        self.assertEqual(self.vm.get_current_balance(), 0)
        self.assertEqual(self.vm.get_current_mode(), VendingMachine.Mode.OPERATION)
        self.assertEqual(self.vm.get_current_sum(), 0)
        self.assertEqual(self.vm.get_coins1(), 0)
        self.assertEqual(self.vm.get_coins2(), 0)
        self.assertEqual(self.vm.get_price(), 5)

    def test_enter_admin_mode_success(self):
        resp = self.vm.enter_admin_mode(117345294655382)
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_current_mode(), VendingMachine.Mode.ADMINISTERING)

    def test_enter_admin_mode_invalid_code(self):
        resp = self.vm.enter_admin_mode(123)
        self.assertEqual(resp, VendingMachine.Response.INVALID_PARAM)
        self.assertEqual(self.vm.get_current_mode(), VendingMachine.Mode.OPERATION)

    def test_enter_admin_mode_with_balance(self):
        # Need to put money first. 
        # But put_coin1/2 are buggy in original code. 
        # Assuming we fix them, or we manually set balance for this test if we want to isolate.
        # Let's try to use public API.
        self.vm.put_coin1() 
        resp = self.vm.enter_admin_mode(117345294655382)
        # Requirement says CANNOT_PERFORM, code had UNSUITABLE_CHANGE
        self.assertEqual(resp, VendingMachine.Response.CANNOT_PERFORM) 

    def test_exit_admin_mode(self):
        self.vm.enter_admin_mode(117345294655382)
        self.vm.exit_admin_mode()
        self.assertEqual(self.vm.get_current_mode(), VendingMachine.Mode.OPERATION)

    def test_fill_products_operation_mode(self):
        # fill_products doesn't check mode in original code? 
        # Requirements: "functioning only in debug mode; ... returns ILLEGAL_OPERATION"
        # Code: 
        # def fill_products(self):
        #     self._num = self._max
        #     return VendingMachine.Response.OK
        # It misses the check!
        resp = self.vm.fill_products()
        self.assertEqual(resp, VendingMachine.Response.ILLEGAL_OPERATION)

    def test_fill_products_admin_mode(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.fill_products()
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_number_of_product(), 40)

    def test_fill_coins_operation_mode(self):
        resp = self.vm.fill_coins(10, 10)
        self.assertEqual(resp, VendingMachine.Response.ILLEGAL_OPERATION)

    def test_fill_coins_admin_mode_success(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.fill_coins(10, 20)
        self.assertEqual(resp, VendingMachine.Response.OK)
        # In admin mode, get_coins returns real values
        self.assertEqual(self.vm.get_coins1(), 10)
        self.assertEqual(self.vm.get_coins2(), 20)
        self.assertEqual(self.vm.get_current_sum(), 10*1 + 20*2)

    def test_fill_coins_invalid_params(self):
        self.vm.enter_admin_mode(117345294655382)
        # c1 <= 0
        self.assertEqual(self.vm.fill_coins(0, 10), VendingMachine.Response.INVALID_PARAM)
        # c2 <= 0
        self.assertEqual(self.vm.fill_coins(10, 0), VendingMachine.Response.INVALID_PARAM)
        # c1 > max
        self.assertEqual(self.vm.fill_coins(51, 10), VendingMachine.Response.INVALID_PARAM)
        # c2 > max
        self.assertEqual(self.vm.fill_coins(10, 51), VendingMachine.Response.INVALID_PARAM)

    def test_set_prices_operation_mode(self):
        resp = self.vm.set_prices(10)
        self.assertEqual(resp, VendingMachine.Response.ILLEGAL_OPERATION)

    def test_set_prices_admin_mode_success(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.set_prices(7)
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_price(), 7)

    def test_set_prices_invalid_param(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.set_prices(0)
        self.assertEqual(resp, VendingMachine.Response.INVALID_PARAM)

    def test_put_coin1_success(self):
        # Initial balance 0
        resp = self.vm.put_coin1()
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_current_balance(), 1)
        # Check internal state via admin mode
        self.vm.enter_admin_mode(117345294655382) # This will fail if balance > 0 per requirements
        # Wait, enter_admin_mode fails if balance > 0. 
        # So we can't check internal coins easily without return_money or using a backdoor.
        # But we can check get_current_balance() in operation mode.

    def test_put_coin1_admin_mode(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.put_coin1()
        self.assertEqual(resp, VendingMachine.Response.ILLEGAL_OPERATION)

    def test_put_coin1_full(self):
        # Fill coins1 to max
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_coins(50, 1)
        self.vm.exit_admin_mode()
        
        resp = self.vm.put_coin1()
        self.assertEqual(resp, VendingMachine.Response.CANNOT_PERFORM)

    def test_put_coin2_success(self):
        resp = self.vm.put_coin2()
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_current_balance(), 2)

    def test_put_coin2_admin_mode(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.put_coin2()
        self.assertEqual(resp, VendingMachine.Response.ILLEGAL_OPERATION)

    def test_put_coin2_full(self):
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_coins(1, 50)
        self.vm.exit_admin_mode()
        
        resp = self.vm.put_coin2()
        self.assertEqual(resp, VendingMachine.Response.CANNOT_PERFORM)

    def test_return_money_empty(self):
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.OK)

    def test_return_money_admin_mode(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.ILLEGAL_OPERATION)

    def test_return_money_simple(self):
        self.vm.put_coin1() # bal 1
        self.vm.put_coin2() # bal 3
        # Machine has 1 coin1, 1 coin2.
        # Return 3. Should give 1 coin2 (2) and 1 coin1 (1).
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_current_balance(), 0)

    def test_return_money_too_big_change(self):
        # We need balance > total coins value.
        # How to achieve this? 
        # put_coin adds to balance AND adds to coins.
        # So balance always equals coins inserted by user.
        # But machine might have other coins?
        # No, get_current_sum returns total value of coins.
        # If we insert coins, they go to machine storage.
        # So balance <= total sum always, unless we manually mess with it or fill_coins reduces it?
        # fill_coins works in admin mode. Balance must be 0 to enter admin mode.
        # So we can't have balance > 0 and change coins.
        # Wait, is it possible to have balance > total coins?
        # Only if we somehow consumed coins without reducing balance? No.
        # Or if we put coins, they are added.
        # Maybe if we put a coin, and it's NOT added to storage but added to balance? No, code adds to both.
        # What if we fill_coins with 0, 0?
        # We can't enter admin mode if balance != 0.
        # So we start with balance 0.
        # We put coin. Balance increases, storage increases.
        # So storage always >= balance.
        # UNLESS give_product reduces storage but not balance? No, give_product reduces balance.
        # So TOO_BIG_CHANGE seems unreachable in normal operation if logic is correct.
        # But we must test it. Maybe we can mock or force state?
        # Or maybe I'm missing a scenario.
        # Ah, "return_money ... if balance > sum of coins ... TOO_BIG_CHANGE".
        # If I put a coin, balance=1, coins1=1. Sum=1. Balance <= Sum.
        # If I buy something? Balance decreases.
        # So it seems unreachable via public API if logic is sound.
        # But for 100% coverage we might need to force it.
        # I will use a helper to force state if needed, or just rely on logic.
        # Actually, if I put coin1, balance=1, coins1=1.
        # If I somehow could set balance=10 but coins=0.
        # I can't via public API.
        # I will access protected members for this specific test to ensure coverage.
        self.vm._balance = 100
        self.vm._coins1 = 0
        self.vm._coins2 = 0
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.TOO_BIG_CHANGE)

    def test_return_money_all_coins2_plus_coins1(self):
        # Case: balance > coins2 * 2.
        # Need to return all coins2 and some coins1.
        # Setup: coins2=1 (val 2), coins1=10 (val 10). Total 12.
        # Balance = 5.
        # Should return 1 coin2 (2) and 3 coins1 (3).
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_coins(10, 1)
        self.vm.exit_admin_mode()
        self.vm._balance = 5 # Force balance
        
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_current_balance(), 0)
        # Check remaining coins
        self.vm.enter_admin_mode(117345294655382)
        self.assertEqual(self.vm.get_coins2(), 0) # Used 1
        self.assertEqual(self.vm.get_coins1(), 7) # Used 3 (5-2=3)

    def test_return_money_only_coins2(self):
        # Case: balance % 2 == 0.
        # Balance 4. Coins2=10.
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_coins(1, 10)
        self.vm._coins1 = 0 # Manually set to 0 as fill_coins(0, ...) is invalid
        self.vm.exit_admin_mode()
        self.vm._balance = 4
        
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.vm.enter_admin_mode(117345294655382)
        self.assertEqual(self.vm.get_coins2(), 8) # 10 - 2

    def test_return_money_unsuitable_no_coins1(self):
        # Case: balance odd, no coins1.
        # Balance 3. Coins2=10, Coins1=0.
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_coins(1, 10)
        self.vm._coins1 = 0 # Manually set to 0
        self.vm.exit_admin_mode()
        self.vm._balance = 3
        
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.UNSUITABLE_CHANGE)

    def test_return_money_mixed(self):
        # Case: balance odd, have coins1.
        # Balance 3. Coins2=10, Coins1=10.
        # Should give 1 coin2 (2) and 1 coin1 (1).
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_coins(10, 10)
        self.vm.exit_admin_mode()
        self.vm._balance = 3
        
        resp = self.vm.return_money()
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.vm.enter_admin_mode(117345294655382)
        self.assertEqual(self.vm.get_coins2(), 9)
        self.assertEqual(self.vm.get_coins1(), 9)

    def test_give_product_admin_mode(self):
        self.vm.enter_admin_mode(117345294655382)
        resp = self.vm.give_product(1)
        self.assertEqual(resp, VendingMachine.Response.ILLEGAL_OPERATION)

    def test_give_product_invalid_param(self):
        self.assertEqual(self.vm.give_product(0), VendingMachine.Response.INVALID_PARAM)
        self.assertEqual(self.vm.give_product(41), VendingMachine.Response.INVALID_PARAM)

    def test_give_product_insufficient_product(self):
        # Default num is 0
        self.assertEqual(self.vm.give_product(1), VendingMachine.Response.INSUFFICIENT_PRODUCT)

    def test_give_product_insufficient_money(self):
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_products()
        self.vm.exit_admin_mode()
        # Price is 5. Balance 0.
        self.assertEqual(self.vm.give_product(1), VendingMachine.Response.INSUFFICIENT_MONEY)

    def test_give_product_insufficient_money_change(self):
        # This corresponds to "if res > self._coins1 * self._coinval1 + self._coins2 * self._coinval2"
        # res = balance - price.
        # If res > total coins in machine.
        # Again, usually balance <= total coins.
        # So res < balance <= total coins.
        # So this check seems unreachable unless we force state.
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_products()
        self.vm.exit_admin_mode()
        
        self.vm._balance = 100
        self.vm._coins1 = 0
        self.vm._coins2 = 0
        # Price 5. Res = 95. Total coins 0.
        self.assertEqual(self.vm.give_product(1), VendingMachine.Response.INSUFFICIENT_MONEY)

    def test_give_product_success_exact(self):
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_products()
        self.vm.fill_coins(10, 10)
        self.vm.exit_admin_mode()
        
        self.vm._balance = 5 # Exact price
        resp = self.vm.give_product(1)
        self.assertEqual(resp, VendingMachine.Response.OK)
        self.assertEqual(self.vm.get_number_of_product(), 39)
        self.assertEqual(self.vm.get_current_balance(), 0)

    def test_give_product_change_all_coins2(self):
        # res > coins2 * 2
        # Price 5. Balance 10. Res 5.
        # Coins2 = 1 (val 2). Coins1 = 10.
        # Change needed: 5.
        # Take all coins2 (2). Remainder 3. Take 3 coins1.
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_products()
        self.vm.fill_coins(10, 1)
        self.vm.exit_admin_mode()
        
        self.vm._balance = 10
        resp = self.vm.give_product(1)
        self.assertEqual(resp, VendingMachine.Response.OK)
        
        self.vm.enter_admin_mode(117345294655382)
        self.assertEqual(self.vm.get_coins2(), 0)
        self.assertEqual(self.vm.get_coins1(), 7)

    def test_give_product_change_even(self):
        # res % 2 == 0
        # Price 5. Balance 9. Res 4.
        # Coins2 = 10.
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_products()
        self.vm.fill_coins(1, 10)
        self.vm._coins1 = 0 # Manually set to 0
        self.vm.exit_admin_mode()
        
        self.vm._balance = 9
        resp = self.vm.give_product(1)
        self.assertEqual(resp, VendingMachine.Response.OK)
        
        self.vm.enter_admin_mode(117345294655382)
        self.assertEqual(self.vm.get_coins2(), 8)

    def test_give_product_change_unsuitable(self):
        # res odd, no coins1
        # Price 5. Balance 8. Res 3.
        # Coins2 = 10. Coins1 = 0.
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_products()
        self.vm.fill_coins(1, 10)
        self.vm._coins1 = 0 # Manually set to 0
        self.vm.exit_admin_mode()
        
        self.vm._balance = 8
        resp = self.vm.give_product(1)
        self.assertEqual(resp, VendingMachine.Response.UNSUITABLE_CHANGE)

    def test_give_product_change_mixed(self):
        # res odd, have coins1
        # Price 5. Balance 8. Res 3.
        # Coins2 = 10. Coins1 = 10.
        self.vm.enter_admin_mode(117345294655382)
        self.vm.fill_products()
        self.vm.fill_coins(10, 10)
        self.vm.exit_admin_mode()
        
        self.vm._balance = 8
        resp = self.vm.give_product(1)
        self.assertEqual(resp, VendingMachine.Response.OK)
        
        self.vm.enter_admin_mode(117345294655382)
        self.assertEqual(self.vm.get_coins2(), 9)
        self.assertEqual(self.vm.get_coins1(), 9)

    def test_get_coins2_operation(self):
        # Buggy method in original
        self.assertEqual(self.vm.get_coins2(), 0)

if __name__ == '__main__':
    unittest.main()