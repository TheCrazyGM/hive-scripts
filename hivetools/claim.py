#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "hive-nectar",
#     "python-dotenv",
# ]
#
# [tool.uv.sources]
# hive-nectar = { git = "https://github.com/srbde/hive-nectar", rev = "main" }
# ///

import os
from typing import Optional, Tuple

from dotenv import load_dotenv
from nectar import Hive
from nectar.account import Account
from nectar.constants import resource_execution_time
from nectar.rc import RC
from nectar.wallet import Wallet


def setup_hive() -> Tuple[Hive, Account]:
    """Setup Hive connection and return hive instance and account."""
    wif = os.getenv("ACTIVE_WIF")
    if not wif:
        raise ValueError("No active WIF found in environment")

    hive = Hive(keys=wif)
    wallet = Wallet(blockchain_instance=hive).getAccountFromPrivateKey(wif)
    if wallet:
        account = Account(
            wallet,
            blockchain_instance=hive,
        )
    return hive, account


def check_claimable_accounts() -> int:
    """Check how many accounts can be claimed with current RC."""
    try:
        hive, account = setup_hive()
        rc = RC(blockchain_instance=hive)

        # Get current mana and claim cost
        current_mana = int(account.get_rc_manabar()["current_mana"])
        claim_cost = hive.get_rc_cost(
            rc.get_resource_count(
                tx_size=300,
                execution_time_count=resource_execution_time[
                    "claim_account_operation_exec_time"
                ],
                new_account_op_count=1,
            )
        )

        # Calculate and display results
        can_claim = current_mana // claim_cost if claim_cost > 0 else 0
        print(f"Current RC mana: {current_mana:,}")
        print(f"Cost per account: {claim_cost:,}")
        print(f"You can claim approximately {can_claim:,} accounts")
        return can_claim

    except Exception as e:
        print(f"Error checking claimable accounts: {e}")
        return 0


def claim_account() -> Optional[dict]:
    """Claim a HIVE account if sufficient RC is available."""
    try:
        hive, account = setup_hive()

        # Get mana before claim
        mana_before = int(account.get_rc_manabar()["current_mana"])
        print(f"Mana before claim: {mana_before:,} RC")

        # Attempt account claim
        tx = hive.claim_account(creator=account.name, fee=None)

        # Get mana after claim and calculate cost
        mana_after = int(account.get_rc_manabar()["current_mana"])
        print(f"Mana after claim: {mana_after:,} RC")
        print(f"Mana cost: {mana_before - mana_after:,} RC")

        return tx

    except Exception as e:
        print(f"Claim account error: {e}")
        return None


def main() -> None:
    """Check claimable accounts and automatically claim if balance is good."""
    load_dotenv()

    can_claim = check_claimable_accounts()

    if can_claim >= 1:
        print("\nBalance is good. Automatically claiming an account...")
        claim_account()
    else:
        print("\nBalance is not sufficient to claim an account.")


if __name__ == "__main__":
    main()
