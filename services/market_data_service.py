import requests


class MarketDataService:
    BINANCE_TRADES_URL = "https://api.binance.com/api/v3/trades"
    BINANCE_AGG_TRADES_URL = "https://api.binance.com/api/v3/aggTrades"
    BINANCE_KLINES_URL = "https://api.binance.com/api/v3/klines"

    BYBIT_RECENT_TRADES_URL = "https://api.bybit.com/v5/market/recent-trade"
    BYBIT_KLINE_URL = "https://api.bybit.com/v5/market/kline"

    HTX_HISTORY_TRADE_URL = "https://api.huobi.pro/market/history/trade"
    HTX_HISTORY_KLINE_URL = "https://api.huobi.pro/market/history/kline"

    REQUEST_TIMEOUT = 10

    def __init__(self, whale_threshold_usdt=100000):
        self.whale_threshold_usdt = whale_threshold_usdt

    def load_all(self):
        return {
            "binance": self.load_binance(),
            "bybit": self.load_bybit(),
            "htx": self.load_htx(),
        }

    def load_binance(self):
        trades = self.get_binance_trades()
        agg_trades = self.get_binance_agg_trades()
        volume = self.get_binance_volume()

        return {
            "exchange": "Binance",
            "trades": trades,
            "aggressive": self.analyze_binance_aggressive(agg_trades),
            "volume": volume,
            "whales": self.find_whales_from_trades(trades),
        }

    def load_bybit(self):
        trades = self.get_bybit_trades()
        volume = self.get_bybit_volume()

        return {
            "exchange": "Bybit",
            "trades": trades,
            "aggressive": self.analyze_bybit_aggressive(trades),
            "volume": volume,
            "whales": self.find_whales_from_trades(trades),
        }

    def load_htx(self):
        trades = self.get_htx_trades()
        volume = self.get_htx_volume()

        return {
            "exchange": "HTX",
            "trades": trades,
            "aggressive": self.analyze_htx_aggressive(trades),
            "volume": volume,
            "whales": self.find_whales_from_trades(trades),
        }

    def get_binance_trades(self):
        response = requests.get(
            self.BINANCE_TRADES_URL,
            params={"symbol": "BTCUSDT", "limit": 30},
            timeout=self.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        result = []
        for item in data:
            price = float(item["price"])
            qty = float(item["qty"])
            quote_qty = float(item.get("quoteQty", price * qty))
            side = "sell" if item["isBuyerMaker"] else "buy"

            result.append({
                "price": price,
                "qty": qty,
                "quote_qty": quote_qty,
                "side": side,
                "time": item["time"],
            })
        return result

    def get_binance_agg_trades(self):
        response = requests.get(
            self.BINANCE_AGG_TRADES_URL,
            params={"symbol": "BTCUSDT", "limit": 30},
            timeout=self.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        result = []
        for item in data:
            price = float(item["p"])
            qty = float(item["q"])
            quote_qty = price * qty
            side = "sell" if item["m"] else "buy"

            result.append({
                "price": price,
                "qty": qty,
                "quote_qty": quote_qty,
                "side": side,
                "time": item["T"],
            })
        return result

    def get_binance_volume(self):
        response = requests.get(
            self.BINANCE_KLINES_URL,
            params={
                "symbol": "BTCUSDT",
                "interval": "1m",
                "limit": 5
            },
            timeout=self.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        candles = []
        total_base_volume = 0.0
        total_quote_volume = 0.0

        for item in data:
            base_volume = float(item[5])
            quote_volume = float(item[7])
            total_base_volume += base_volume
            total_quote_volume += quote_volume

            candles.append({
                "open_time": item[0],
                "base_volume": base_volume,
                "quote_volume": quote_volume,
            })

        return {
            "candles": candles,
            "total_base_volume": total_base_volume,
            "total_quote_volume": total_quote_volume,
        }

    def get_bybit_trades(self):
        response = requests.get(
            self.BYBIT_RECENT_TRADES_URL,
            params={
                "category": "spot",
                "symbol": "BTCUSDT",
                "limit": 30
            },
            timeout=self.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        items = data["result"]["list"]
        result = []

        for item in items:
            price = float(item["price"])
            qty = float(item["size"])
            quote_qty = price * qty
            side = item["side"].lower()

            result.append({
                "price": price,
                "qty": qty,
                "quote_qty": quote_qty,
                "side": side,
                "time": int(item["time"]),
                "is_block_trade": item.get("isBlockTrade", False),
            })
        return result

    def get_bybit_volume(self):
        response = requests.get(
            self.BYBIT_KLINE_URL,
            params={
                "category": "spot",
                "symbol": "BTCUSDT",
                "interval": "1",
                "limit": 5
            },
            timeout=self.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        items = data["result"]["list"]
        candles = []
        total_base_volume = 0.0
        total_quote_volume = 0.0

        for item in items:
            base_volume = float(item[5])
            quote_volume = float(item[6])

            total_base_volume += base_volume
            total_quote_volume += quote_volume

            candles.append({
                "open_time": int(item[0]),
                "base_volume": base_volume,
                "quote_volume": quote_volume,
            })

        return {
            "candles": candles,
            "total_base_volume": total_base_volume,
            "total_quote_volume": total_quote_volume,
        }

    def get_htx_trades(self):
        response = requests.get(
            self.HTX_HISTORY_TRADE_URL,
            params={
                "symbol": "btcusdt",
                "size": 10
            },
            timeout=self.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        result = []

        for batch in data["data"]:
            for item in batch["data"]:
                price = float(item["price"])
                qty = float(item["amount"])
                quote_qty = price * qty
                side = item["direction"].lower()

                result.append({
                    "price": price,
                    "qty": qty,
                    "quote_qty": quote_qty,
                    "side": side,
                    "time": item["ts"],
                })

        result.sort(key=lambda x: x["time"], reverse=True)
        return result[:30]

    def get_htx_volume(self):
        response = requests.get(
            self.HTX_HISTORY_KLINE_URL,
            params={
                "symbol": "btcusdt",
                "period": "1min",
                "size": 5
            },
            timeout=self.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        candles = []
        total_base_volume = 0.0
        total_quote_volume = 0.0

        for item in data["data"]:
            base_volume = float(item["amount"])
            quote_volume = float(item["vol"])

            total_base_volume += base_volume
            total_quote_volume += quote_volume

            candles.append({
                "open_time": item["id"],
                "base_volume": base_volume,
                "quote_volume": quote_volume,
            })

        return {
            "candles": candles,
            "total_base_volume": total_base_volume,
            "total_quote_volume": total_quote_volume,
        }

    def analyze_binance_aggressive(self, trades):
        buy_count = 0
        sell_count = 0
        buy_quote = 0.0
        sell_quote = 0.0

        for trade in trades:
            if trade["side"] == "buy":
                buy_count += 1
                buy_quote += trade["quote_qty"]
            else:
                sell_count += 1
                sell_quote += trade["quote_qty"]

        return {
            "buy_count": buy_count,
            "sell_count": sell_count,
            "buy_quote": buy_quote,
            "sell_quote": sell_quote,
        }

    def analyze_bybit_aggressive(self, trades):
        buy_count = 0
        sell_count = 0
        buy_quote = 0.0
        sell_quote = 0.0

        for trade in trades:
            if trade["side"] == "buy":
                buy_count += 1
                buy_quote += trade["quote_qty"]
            else:
                sell_count += 1
                sell_quote += trade["quote_qty"]

        return {
            "buy_count": buy_count,
            "sell_count": sell_count,
            "buy_quote": buy_quote,
            "sell_quote": sell_quote,
        }

    def analyze_htx_aggressive(self, trades):
        buy_count = 0
        sell_count = 0
        buy_quote = 0.0
        sell_quote = 0.0

        for trade in trades:
            if trade["side"] == "buy":
                buy_count += 1
                buy_quote += trade["quote_qty"]
            else:
                sell_count += 1
                sell_quote += trade["quote_qty"]

        return {
            "buy_count": buy_count,
            "sell_count": sell_count,
            "buy_quote": buy_quote,
            "sell_quote": sell_quote,
        }

    def find_whales_from_trades(self, trades):
        whales = []

        for trade in trades:
            if trade["quote_qty"] >= self.whale_threshold_usdt:
                whales.append(trade)

        return whales[:10]