from fruitbot import Client
from fruitbot.utils import Utils
from fruitbot.enums import CardPackTypes
from fruitbot.exceptions import UnknownError
from colorama import Fore
from time import time, sleep
import sys

restore_code = "crack93023777"
bot = Client(session_name=restore_code, restore_key=restore_code)
constants = bot.getConstants()
player_data = bot.loadPlayer(True)
all_cards = bot.getAllCardsInfo()


def chooseActionAfterMining():
    print(f"""What to do with mined gold?
    {Fore.GREEN}1. Donate to your tribe
    2. Deposit in the bank (Until it has storage capacity.)
    3. Buy crystal card packs
    4. Buy monster card packs
    5. Nothing""")

    while True:
        try:
            task = int(input(f"{Fore.RESET}Please enter the number of your choice: "))
        except ValueError:
            print(f"{Fore.RED}Invalid input. try again")
            continue

        if 1 <= task <= 5:
            if task == 1 and player_data['tribe_permission'] == 0:
                print(f"{Fore.RED}You belong to no tribe. choose another option.")
                continue
            return task
        else:
            print(f"{Fore.RED}The number must be between 1 and 5.")


def getMiningTimeAndRate():
    if not player_data.get('gold_building_assigned_cards'):
        print(f"{Fore.RED}You must assign at least one card in the mine.")
        sys.exit()
    mine_level = player_data['gold_building_level']
    mine_storage_limit = constants['gold_building_capacity_list'][mine_level]
    gold_rate = Utils.calculateGoldMiningPerHour(player_data['gold_building_assigned_cards'])
    return Utils.getMineOverflowDuration(gold_rate, mine_storage_limit), gold_rate


def startMiningTimer(elapsed_time, timer, mining_rate):
    for i in range(elapsed_time, timer):
        print(f"\r{Fore.CYAN}Mining gold... {Fore.GREEN}time: {i}s {Fore.YELLOW}gold: {(mining_rate // 3600) * i}",
              end="")
        sleep(1)

def collectGold():
    for i in range(6):
        try:
            return bot.collectMinedGold()
        except UnknownError:
            continue
        except Exception as e:
            print(f"{Fore.RED}Error: {e}")
            break
    print(f"{Fore.RED}Unfortunately, there is an issue with the gold collection.")
    sys.exit()

def doTask(player_gold, task_number):
    print(f"\r{Fore.GREEN}Player gold: {player_gold}")
    try:
        if task_number == 1 and player_gold >= 100:
            response = bot.donateTribe(player_data['tribe']['id'], player_gold)
            print(f"{Fore.MAGENTA}{player_gold} gold was donated to the tribe. Tribe's gold: {response['tribe_gold']}")

        elif task_number == 2:
            response = bot.depositToBank(player_gold)
            print(f"{Fore.MAGENTA}{response['added_balance']} gold has been added to bank. bank gold: {response['bank_account_balance']}")

        elif (task_number == 3 and player_gold >= 3_000_000) or (task_number == 4 and player_gold >= 2_500_000):
            response = bot.buyCardPack(CardPackTypes.CRYSTAL_PACK if task_number == 3 else CardPackTypes.MONSTER_PACK)
            print(
                f"{Fore.MAGENTA}A '{all_cards[str(response['cards'][0]['base_card_id'])]['name']}' card has been bought.")

    except Exception as e:
        print(f"{Fore.RED}Error: {e}")


def main():
    task_number = chooseActionAfterMining()
    mining_time, mining_rate = getMiningTimeAndRate()
    print(f"\n{Fore.CYAN}starting...")
    while True:
        response = collectGold()
        if response == [] or not response['gold_collection_allowed']:
            print(f"{Fore.RED}Your IP has been banned or you are limited in collecting gold")
        time_before_task = int(time())
        doTask(response["player_gold"], task_number)

        startMiningTimer(int(time()) - time_before_task, mining_time, mining_rate)


if __name__ == "__main__":
    main()
