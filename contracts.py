#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 获取主力合约.py
# 根据当前时间动态获取铁矿石期货持仓合约和主力合约

from datetime import datetime


def get_delivery_months():
    """获取需要持仓的月份列表"""
    return [1, 5, 9]


def get_contracts_for_month(current_year, current_month):
    """
    获取当前应持仓的所有合约

    规则：对于01、05、09三个月份，找到未来的合约Y，使得 Y年M月 - 当前月 > 0

    Returns:
        dict: {1: 'I2701', 5: 'I2605', 9: 'I2609'}
    """
    months = get_delivery_months()
    contracts = {}

    for m in months:
        year = current_year
        while True:
            # 计算 (Y年M月 - 当前月) 是否 > 0
            # 用月份差判断：if M > current_month, then (Y年M月 - 当前月) > 0
            if m > current_month:
                # 同年，月份够大
                contracts[m] = f'I{year % 100:02d}{m:02d}'
                break
            elif m == current_month:
                # 交割月就是当月，说明即将到期或已到期，找下一年
                year += 1
                contracts[m] = f'I{year % 100:02d}{m:02d}'
                break
            else:
                # m < current_month，需要找下一年的合约
                year += 1
                contracts[m] = f'I{year % 100:02d}{m:02d}'
                break

    return contracts


def get_main_contract(contracts, current_month):
    """
    从持仓合约中获取主力合约

    规则：在三个持仓合约中，选取距离当前月份最近的合约

    Args:
        contracts: dict {月份: 'IYYMM'}
        current_month: int 1-12

    Returns:
        str: 主力合约代码，如 'I2605'
    """
    main_month = None
    min_diff = float('inf')

    for m, contract in contracts.items():
        if m > current_month:
            diff = m - current_month
        else:
            # 如果交割月已过，说明即将到期（差值小）
            diff = 12 - current_month + m

        if diff < min_diff:
            min_diff = diff
            main_month = m

    return contracts[main_month]


