#!/usr/bin/env python3
"""Chinese RMB Amount to Uppercase & Invoice Title Formatter CLI."""
from __future__ import annotations

import argparse
import re
import sys

CN_NUM = "零壹贰叁肆伍陆柒捌玖"
CN_UNIT = ["", "拾", "佰", "仟"]
CN_BIG = ["", "万", "亿", "兆"]


def rmb_to_upper(amount: float | str) -> str:
    val = round(float(amount), 2)
    if val < 0:
        return "负" + rmb_to_upper(-val)
    if val == 0:
        return "零元整"
    cents_total = int(round(val * 100))
    yuan = cents_total // 100
    jiao = (cents_total // 10) % 10
    fen = cents_total % 10

    if yuan == 0:
        int_str = ""
    else:
        s = str(yuan)
        groups = []
        while s:
            groups.append(s[-4:])
            s = s[:-4]
        parts = []
        for idx, g in enumerate(groups):
            g_str = ""
            zero_flag = False
            n = len(g)
            for i, ch in enumerate(g):
                d = int(ch)
                pos = n - 1 - i
                if d == 0:
                    zero_flag = True
                else:
                    if zero_flag and (g_str or idx < len(groups) - 1):
                        g_str += "零"
                    g_str += CN_NUM[d] + CN_UNIT[pos]
                    zero_flag = False
            if g_str:
                parts.append(g_str + CN_BIG[idx])
            elif parts and not parts[-1].startswith("零"):
                parts.append("零")
        int_str = "".join(reversed(parts)).rstrip("零") + "元"

    if jiao == 0 and fen == 0:
        return int_str + "整"
    dec_str = ""
    if jiao > 0:
        dec_str += CN_NUM[jiao] + "角"
    elif yuan > 0 and fen > 0:
        dec_str += "零"
    if fen > 0:
        dec_str += CN_NUM[fen] + "分"
    return int_str + dec_str


def validate_tax_id(tax_id: str) -> bool:
    return bool(re.fullmatch(r"[0-9A-HJ-NPQRTUWXY]{15}|[0-9A-HJ-NPQRTUWXY]{18}|[0-9A-HJ-NPQRTUWXY]{20}", tax_id.strip().upper()))


def self_test() -> None:
    assert rmb_to_upper(0) == "零元整"
    assert rmb_to_upper(10.05) == "壹拾元零伍分"
    assert rmb_to_upper(10050.50) == "壹万零伍拾元伍角"
    assert rmb_to_upper(123456.78) == "壹拾贰万叁仟肆佰伍拾陆元柒角捌分"
    assert validate_tax_id("91110000100000000X")
    print("SELF_TEST_OK cn-invoice-title-fmt")


def main() -> int:
    parser = argparse.ArgumentParser(description="CN Invoice Title & RMB Uppercase Tool")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--amount", type=float, default=10050.50)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    print(rmb_to_upper(args.amount))
    return 0


if __name__ == "__main__":
    sys.exit(main())
