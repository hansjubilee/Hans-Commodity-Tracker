"""
Tests for project.py
Run with: pytest test_project.py
"""
import os
import json
import pytest
import pandas as pd
from unittest.mock import patch, MagicMock

from project import (
    get_ticker,
    get_price,
    format_quotes,
    load_watchlist,
    save_watchlist,
)


def test_get_ticker():
    """get_ticker should convert friendly names to Yahoo tickers."""
    assert get_ticker("crude") == "CL=F"
    assert get_ticker("gold") == "GC=F"
    assert get_ticker("WHEAT") == "ZW=F"
    assert get_ticker(" coffee ") == "KC=F"

    with pytest.raises(ValueError):
        get_ticker("unobtanium")
    with pytest.raises(ValueError):
        get_ticker("")


def test_get_price():
    """get_price should return a properly formatted quote dict."""
    fake_data = pd.DataFrame({"Close": [80.0, 82.0]})

    with patch("project.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = fake_data
        quote = get_price("crude")

    assert quote["name"] == "crude"
    assert quote["ticker"] == "CL=F"
    assert quote["price"] == 82.0
    assert quote["change"] == 2.0
    assert quote["percent"] == 2.5


def test_get_price_no_data():
    """get_price should raise RuntimeError when no data is returned."""
    fake_data = pd.DataFrame({"Close": []})

    with patch("project.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = fake_data
        with pytest.raises(RuntimeError):
            get_price("crude")


def test_format_quotes():
    """format_quotes should produce a table with all the input data."""
    assert format_quotes([]) == "No quotes to display."

    quotes = [
        {"name": "crude", "ticker": "CL=F", "price": 82.5, "change": 1.5, "percent": 1.85},
        {"name": "gold", "ticker": "GC=F", "price": 1950.0, "change": -10.0, "percent": -0.51},
    ]
    output = format_quotes(quotes)
    assert "crude" in output
    assert "CL=F" in output
    assert "82.50" in output
    assert "1950.00" in output
    assert "up" in output
    assert "down" in output


def test_watchlist(tmp_path, monkeypatch):
    """load_watchlist and save_watchlist should round-trip correctly."""
    # Redirect the watchlist file to a temp location
    test_file = tmp_path / "watchlist.json"
    monkeypatch.setattr("project.WATCHLIST_FILE", str(test_file))

    # Empty when file does not exist
    assert load_watchlist() == []

    # Save then reload
    save_watchlist(["crude", "gold", "wheat"])
    assert load_watchlist() == ["crude", "gold", "wheat"]
