import unrealsdk
from Mods.ModMenu import EnabledSaveType, Hook, SDKMod, OptionManager, RegisterMod


class DropChanceMultiplier(SDKMod):
    Name = "Drop Chance Setter"
    Description = "Sets the enemy loot chance for specific rarities."
    Author = "Foxis33"
    Version = "1.0"
    SaveEnabledState = EnabledSaveType.LoadOnMainMenu

    boosted_entries = set()

    def __init__(self):
        self.multiplier_option = OptionManager.Options.Slider(
            "Drop Multiplier", "How often should loot be dropped from the same Lootpool.", 1, 0, 100, 1
        )
        self.debug_enabled = OptionManager.Options.Boolean(
            Caption="Enable Debug Logs",
            Description="Enables all the optional logs to be outputted to the console",
            StartingValue=False
        )
        self.Options = [self.multiplier_option, self.debug_enabled]

    def debug_log(self, value):
        if self.debug_enabled.CurrentValue:
            unrealsdk.Log(value)

    def is_legendary_balance(self, balance):
        try:
            leg0 = "Legendary" in balance.Name or "legendary" in balance.Name
            self.debug_log(f"Leg0 is {leg0}")
        except:
            self.debug_log(f"Leg0 Fail")
            leg0 = False

        try:
            leg1 = "Legendary" in balance.outer.Name or "legendary" in balance.outer.Name
            self.debug_log(f"Leg1 is {leg1}")
        except:
            self.debug_log(f"Leg1 Fail")
            leg1 = False

        try:
            leg2 = "Legendary" in balance.outer.outer.Name or "legendary" in balance.outer.outer.Name
            self.debug_log(f"Leg2 is {leg2}")
        except:
            self.debug_log(f"Leg2 Fail")
            leg2 = False

        return leg0 or leg1 or leg2

    def is_dedicated_legendary_pool(self, pool):
        try:
            items = pool.BalancedItems
        except:
            self.debug_log("No BalancedItems found for pool")
            return False

        if not (1 <= len(items) <= 3):
            self.debug_log("Pool size is wrong")
            return False

        self.debug_log(items)

        for item in items:
            try:
                balance = item.InvBalanceDefinition
                is_legendary = self.is_legendary_balance(balance)
                self.debug_log(f"- Balance is: {balance}")
                self.debug_log(f"- Is Legendary: {is_legendary}")

                if balance and is_legendary:
                    return True
            except:
                pass

    @Hook("WillowGame.WillowPawn.DropLootOnDeath")
    def Loot(self, caller: unrealsdk.UObject, function: unrealsdk.UFunction, params: unrealsdk.FStruct) -> bool:
        self.debug_log("--- Enemy Data")
        for pool in caller.ItemPoolList:
            self.debug_log("-- Pool Checks:")
            if self.is_dedicated_legendary_pool(pool.ItemPool):
                self.debug_log("Legendary Pool Found")
                pool.PoolProbability.BaseValueAttribute = None
                pool.PoolProbability.BaseValueConstant = self.multiplier_option.CurrentValue / 100
                pool.PoolProbability.BaseValueScaleConstant = 1
                self.debug_log(pool)
                
        return True

RegisterMod(DropChanceMultiplier())
