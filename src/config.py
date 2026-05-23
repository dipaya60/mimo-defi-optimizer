import os

class Config:
    MIMO_API_KEY = os.getenv("MIMO_API_KEY", "")
    MIMO_BASE_URL = os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
    MIMO_MODEL = os.getenv("MIMO_MODEL", "MiMo-V2.5-Pro")
    DEFAULT_CHAINS = ["ethereum", "arbitrum", "optimism", "polygon", "base"]
    DEFAULT_TOKENS = ["ETH", "USDC", "USDT", "DAI", "WBTC"]
    RISK_TOLERANCE = os.getenv("RISK_TOLERANCE", "medium")
