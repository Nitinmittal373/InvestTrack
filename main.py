from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from datetime import datetime
from enum import Enum

app=FastAPI()
portfolios=[]
assets=[]
transactions=[]
market_prices=[]

class PortfolioCreate(BaseModel):
    portfolio_name : str=Field(min_length=2,max_length=50)
    owner_name:str=Field(min_length=2)
    initial_balance:float=Field(ge=0)

class PortfolioUpdate(BaseModel):
    portfolio_name : str | None =Field(default=None,min_length=2,max_length=50)
    owner_name:str | None =Field(default=None,min_length=2)
    initial_balance:float | None =Field(default=None,ge=0)

class AssetCreate(BaseModel):
    asset_name: str = Field(min_length=2)
    symbol: str = Field(min_length=1)

class AssetUpdate(BaseModel):
    asset_name: str | None = Field(default=None, min_length=2)
    symbol: str | None = Field(default=None, min_length=1)

class TransactionType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class TransactionCreate(BaseModel):
    transaction_type: TransactionType
    quantity: int = Field(gt=0)
    price: float = Field(gt=0)

class MarketPriceUpdate(BaseModel):
    current_price: float = Field(gt=0)


@app.get("/")
def home():
    return {"message":"Welcome to InvestTrack"}

@app.post("/portfolios")
def add(data:PortfolioCreate):
    next_id = max((item["id"] for item in portfolios), default=0)+1
    data=data.model_dump()
    data["id"]=next_id
    portfolios.append(data)
    return data

@app.get("/portfolios")
def get_portfolios():
    if len(portfolios)==0:
        return []
    return portfolios

@app.get("/portfolios/{portfolio_id}")
def get_portfolio(portfolio_id : int):
    for item in portfolios:
        if item["id"]==portfolio_id:
            return item
    raise HTTPException(
        status_code=404,
        detail="Portfolio not found."
    )

@app.patch("/portfolios/{portfolio_id}")
def update_portfolio(portfolio_id : int, data:PortfolioUpdate):
    portfolio=None
    for item in portfolios:
        if item["id"]==portfolio_id:
            portfolio=item
            break
    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )
    updated_data=data.model_dump(exclude_unset=True)
    portfolio.update(updated_data)
    return portfolio


@app.delete("/portfolios/{portfolio_id}")
def delete_portfolio(portfolio_id: int):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    # Get all asset IDs belonging to this portfolio
    portfolio_asset_ids = []

    for item in assets:
        if item["portfolio_id"] == portfolio_id:
            portfolio_asset_ids.append(item["id"])

    # Delete related transactions
    transactions[:] = [
        item for item in transactions
        if item["portfolio_id"] != portfolio_id
    ]

    # Delete related market prices
    market_prices[:] = [
        item for item in market_prices
        if item["asset_id"] not in portfolio_asset_ids
    ]

    # Delete related assets
    assets[:] = [
        item for item in assets
        if item["portfolio_id"] != portfolio_id
    ]

    # Finally, delete the portfolio
    portfolios.remove(portfolio)

    return {
        "message": "Portfolio and all related data deleted successfully",
        "deleted_assets": len(portfolio_asset_ids)
    }


@app.post("/portfolios/{portfolio_id}/assets")
def add_asset(portfolio_id: int, data: AssetCreate):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset_data = data.model_dump()

    next_id = max((item["id"] for item in assets), default=0) + 1

    asset_data["id"] = next_id
    asset_data["portfolio_id"] = portfolio_id

    assets.append(asset_data)

    return asset_data

@app.get("/portfolios/{portfolio_id}/assets")
def get_assets(portfolio_id:int):
    portfolio=None
    for item in portfolios:
        if item["id"]==portfolio_id:
            portfolio=item
            break
    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )
    asset=[]
    for item in assets:
        if item["portfolio_id"]==portfolio_id:
            asset.append(item)
    return asset

@app.get("/portfolios/{portfolio_id}/assets/{asset_id}")
def get_asset(portfolio_id:int,asset_id:int):
    portfolio=None
    for item in portfolios:
        if item["id"]==portfolio_id:
            portfolio=item
            break
    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )
    asset=None
    for item in assets:
        if item["portfolio_id"]==portfolio_id and item["id"]==asset_id:
            asset=item
            break
    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )
    return asset

@app.patch("/portfolios/{portfolio_id}/assets/{asset_id}")
def update_asset(portfolio_id: int, asset_id: int, data: AssetUpdate):

    portfolio = None
    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset = None
    for item in assets:
        if item["portfolio_id"] == portfolio_id and item["id"] == asset_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )

    updated_data = data.model_dump(exclude_unset=True)

    asset.update(updated_data)

    return asset



@app.delete("/portfolios/{portfolio_id}/assets/{asset_id}")
def delete_asset(portfolio_id: int, asset_id: int):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset = None

    for item in assets:
        if item["id"] == asset_id and item["portfolio_id"] == portfolio_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )

    # Delete all transactions belonging to this asset
    transactions[:] = [
        item for item in transactions
        if item["asset_id"] != asset_id
    ]

    # Delete its market-price record
    market_prices[:] = [
        item for item in market_prices
        if item["asset_id"] != asset_id
    ]

    # Delete the asset
    assets.remove(asset)

    return {
        "message": "Asset and all related data deleted successfully"
    }


@app.post("/portfolios/{portfolio_id}/assets/{asset_id}/transactions")
def add_transactions(portfolio_id:int,asset_id:int,data:TransactionCreate):
    portfolio = None
    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset = None
    for item in assets:
        if item["id"] == asset_id and item["portfolio_id"] == portfolio_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )

    if data.transaction_type != TransactionType.BUY:
        raise HTTPException(
            status_code=400,
            detail="This endpoint only supports BUY transactions."
        )

    transaction_data = data.model_dump()

    next_id = max(
        (item["id"] for item in transactions),
        default=0
    ) + 1

    transaction_data["id"] = next_id
    transaction_data["portfolio_id"] = portfolio_id
    transaction_data["transaction_date"] = datetime.now().isoformat()
    transaction_data["asset_id"] = asset_id

    transactions.append(transaction_data)

    return transaction_data

def calculate_holdings(asset_id: int):
    total_bought = 0
    total_sold = 0

    for item in transactions:
        if item["asset_id"] == asset_id:
            if item["transaction_type"] == TransactionType.BUY:
                total_bought += item["quantity"]

            elif item["transaction_type"] == TransactionType.SELL:
                total_sold += item["quantity"]

    return total_bought - total_sold



def calculate_asset_summary(asset_id: int):

    # Get all transactions belonging to this asset
    asset_transactions = [
        item for item in transactions
        if item["asset_id"] == asset_id
    ]

    # Sort transactions chronologically
    asset_transactions.sort(
        key=lambda item: item["transaction_date"]
    )

    # Initialize running variables
    current_quantity = 0
    average_buy_price = 0

    total_bought = 0
    total_sold = 0

    total_buy_value = 0
    total_sell_value = 0

    realized_profit_loss = 0

    # Process transactions one by one
    for item in asset_transactions:

        quantity = item["quantity"]
        price = item["price"]

        if item["transaction_type"] == TransactionType.BUY:

            purchase_value = quantity * price

            total_bought += quantity
            total_buy_value += purchase_value

            new_quantity = current_quantity + quantity

            total_cost = (
                current_quantity * average_buy_price
            ) + purchase_value

            average_buy_price = total_cost / new_quantity

            current_quantity = new_quantity

        elif item["transaction_type"] == TransactionType.SELL:

            if quantity > current_quantity:
                raise ValueError(
                    "Insufficient holdings for this sale."
                )

            sale_value = quantity * price

            total_sold += quantity
            total_sell_value += sale_value

            realized_profit_loss += (
                quantity * (price - average_buy_price)
            )

            current_quantity -= quantity

    return {
        "total_bought": total_bought,
        "total_sold": total_sold,
        "current_quantity": current_quantity,
        "total_buy_value": round(total_buy_value, 2),
        "average_buy_price": round(average_buy_price, 2),
        "total_sell_value": round(total_sell_value, 2),
        "realized_profit_loss": round(realized_profit_loss, 2)
    }

def calculate_asset_valuation(asset_id: int):

    summary = calculate_asset_summary(asset_id)

    current_price = None

    for item in market_prices:
        if item["asset_id"] == asset_id:
            current_price = item["current_price"]
            break

    current_quantity = summary["current_quantity"]
    average_buy_price = summary["average_buy_price"]

    if current_price is None:

        return {
            "price_available": False,
            "current_price": None,
            "current_quantity": current_quantity,
            "current_market_value": None,
            "invested_value": round(
                current_quantity * average_buy_price, 2
            ),
            "unrealized_profit_loss": None
        }

    current_market_value = current_quantity * current_price

    invested_value = current_quantity * average_buy_price

    unrealized_profit_loss = current_market_value - invested_value

    return {
        "price_available": True,
        "current_price": current_price,
        "current_quantity": current_quantity,
        "current_market_value": round(current_market_value, 2),
        "invested_value": round(invested_value, 2),
        "unrealized_profit_loss": round(unrealized_profit_loss, 2)
    }

def calculate_portfolio_valuation(portfolio_id: int):

    total_market_value = 0
    total_invested_value = 0
    total_realized_profit_loss = 0
    total_unrealized_profit_loss = 0

    priced_assets = 0
    unpriced_assets = 0

    for asset in assets:

        if asset["portfolio_id"] == portfolio_id:

            asset_id = asset["id"]

            valuation = calculate_asset_valuation(asset_id)

            summary = calculate_asset_summary(asset_id)

            total_realized_profit_loss += summary["realized_profit_loss"]

            if valuation["price_available"]:

                priced_assets += 1

                total_market_value += valuation["current_market_value"]

                total_invested_value += valuation["invested_value"]

                total_unrealized_profit_loss += valuation["unrealized_profit_loss"]

            else:

                unpriced_assets += 1

    total_profit_loss = (
        total_realized_profit_loss
        + total_unrealized_profit_loss
    )

    return {
        "total_market_value": round(total_market_value, 2),
        "total_invested_value": round(total_invested_value, 2),
        "total_realized_profit_loss": round(total_realized_profit_loss, 2),
        "total_unrealized_profit_loss": round(total_unrealized_profit_loss, 2),
        "total_profit_loss": round(total_profit_loss, 2),
        "priced_assets": priced_assets,
        "unpriced_assets": unpriced_assets
    }

@app.post("/portfolios/{portfolio_id}/assets/{asset_id}/sell")
def sell_asset(
    portfolio_id: int,
    asset_id: int,
    data: TransactionCreate
):
    portfolio = None
    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(status_code=404, detail="Portfolio not found.")

    asset = None
    for item in assets:
        if item["id"] == asset_id and item["portfolio_id"] == portfolio_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found.")

    if data.transaction_type != TransactionType.SELL:
        raise HTTPException(
            status_code=400,
            detail="This endpoint only supports SELL transactions."
        )

    available_quantity = calculate_holdings(asset_id)

    if data.quantity > available_quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient holdings. Available quantity: {available_quantity}"
        )

    transaction_data = data.model_dump()

    next_id = max((item["id"] for item in transactions), default=0) + 1

    transaction_data["id"] = next_id
    transaction_data["portfolio_id"] = portfolio_id
    transaction_data["transaction_date"] = datetime.now().isoformat()
    transaction_data["asset_id"] = asset_id

    transactions.append(transaction_data)

    return transaction_data

@app.get("/portfolios/{portfolio_id}/assets/{asset_id}/summary")
def get_asset_summary(portfolio_id: int, asset_id: int):

    # Check whether portfolio exists
    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset = None

    for item in assets:
        if item["id"] == asset_id and item["portfolio_id"] == portfolio_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )

    summary = calculate_asset_summary(asset_id)

    return {
        "asset_id": asset_id,
        "asset_name": asset["asset_name"],
        "symbol": asset["symbol"],
        "summary": summary
    }


@app.get("/portfolios/{portfolio_id}/summary")
def get_portfolio_summary(portfolio_id: int):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    portfolio_assets = []

    total_quantity = 0
    total_buy_value = 0
    total_sell_value = 0
    total_transactions = 0

    for asset in assets:

        if asset["portfolio_id"] == portfolio_id:

            summary = calculate_asset_summary(asset["id"])

            portfolio_assets.append({
                "asset_id": asset["id"],
                "asset_name": asset["asset_name"],
                "symbol": asset["symbol"],
                "summary": summary
            })

            total_quantity += summary["current_quantity"]
            total_buy_value += summary["total_buy_value"]
            total_sell_value += summary["total_sell_value"]

    for transaction in transactions:
        if transaction["portfolio_id"] == portfolio_id:
            total_transactions += 1

    return {
        "portfolio_id": portfolio_id,
        "portfolio_name": portfolio["portfolio_name"],
        "total_assets": len(portfolio_assets),
        "total_transactions": total_transactions,
        "total_quantity": total_quantity,
        "total_buy_value": round(total_buy_value, 2),
        "total_sell_value": round(total_sell_value, 2),
        "assets": portfolio_assets
    }


@app.patch("/portfolios/{portfolio_id}/assets/{asset_id}/market-price")
def update_market_price(
    portfolio_id: int,
    asset_id: int,
    data: MarketPriceUpdate
):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset = None

    for item in assets:
        if item["id"] == asset_id and item["portfolio_id"] == portfolio_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )

    price_record = None

    for item in market_prices:
        if item["asset_id"] == asset_id:
            price_record = item
            break

    if price_record is None:
        price_record = {
            "asset_id": asset_id,
            "current_price": data.current_price
        }
        market_prices.append(price_record)

    else:
        price_record["current_price"] = data.current_price

    return price_record

@app.get("/portfolios/{portfolio_id}/assets/{asset_id}/valuation")
def get_asset_valuation(portfolio_id: int, asset_id: int):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset = None

    for item in assets:
        if item["id"] == asset_id and item["portfolio_id"] == portfolio_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )

    valuation = calculate_asset_valuation(asset_id)

    return {
        "asset_id": asset_id,
        "asset_name": asset["asset_name"],
        "symbol": asset["symbol"],
        "valuation": valuation
    }


@app.get("/portfolios/{portfolio_id}/valuation")
def get_portfolio_valuation(portfolio_id: int):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    valuation = calculate_portfolio_valuation(portfolio_id)

    return {
        "portfolio_id": portfolio_id,
        "portfolio_name": portfolio["portfolio_name"],
        "valuation": valuation
    }

@app.get("/portfolios/{portfolio_id}/assets/{asset_id}/transactions")
def get_asset_transactions(portfolio_id: int, asset_id: int):

    portfolio = None

    for item in portfolios:
        if item["id"] == portfolio_id:
            portfolio = item
            break

    if portfolio is None:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found."
        )

    asset = None

    for item in assets:
        if item["id"] == asset_id and item["portfolio_id"] == portfolio_id:
            asset = item
            break

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found."
        )

    asset_transactions = []

    for item in transactions:
        if item["asset_id"] == asset_id:
            asset_transactions.append(item)

    asset_transactions.sort(
        key=lambda item: (item["transaction_date"], item["id"]),
        reverse=True
    )

    return {
        "asset_id": asset_id,
        "asset_name": asset["asset_name"],
        "total_transactions": len(asset_transactions),
        "transactions": asset_transactions
    }