def chaikin_money_flow(high, low, close, volume, period=21):
    """
    Calculate the Chaikin Money Flow (CMF) indicator.

    Parameters:
    high (list): List of high prices.
    low (list): List of low prices.
    close (list): List of close prices.
    volume (list): List of volumes.
    period (int): The number of periods to calculate the CMF.

    Returns:
    list: Chaikin Money Flow values.
    """
    if len(high) < period or len(low) < period or len(close) < period or len(volume) < period:
        raise ValueError("Input lists must be at least as long as the period.")

    cmf = []
    for i in range(period - 1, len(close)):
        money_flow_multiplier = ((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i]) if (high[i] - low[i]) != 0 else 0
        money_flow_volume = money_flow_multiplier * volume[i]
        
        if i < period:
            cmf.append(money_flow_volume)
        else:
            cmf.append((cmf[-1] * (period - 1) + money_flow_volume) / period)

    return cmf