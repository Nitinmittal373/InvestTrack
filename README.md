# InvestTrack

InvestTrack is a portfolio tracking backend built using Python and FastAPI.

It helps users manage investment portfolios, track assets, record BUY and SELL transactions, and calculate portfolio performance.

## Features

- Create, view, update and delete portfolios.
- Add and manage assets inside portfolios.
- Record BUY and SELL transactions.
- View transaction history.
- Calculate asset and portfolio summaries.
- Update market prices manually.
- Calculate current market value.
- Track realized and unrealized profit/loss.

## Tech Stack

- Python
- FastAPI
- Pydantic
- Uvicorn

## Run Locally

1. Clone the repository.
2. Install dependencies:

   `pip install fastapi uvicorn`

3. Start the server:

   `python -m uvicorn main:app --reload`

4. Open the API documentation:

   `http://127.0.0.1:8000/docs`

## Current Status

The project currently uses in-memory storage. Database integration and frontend development are planned for future updates.