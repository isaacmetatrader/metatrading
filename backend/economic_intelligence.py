"""
Economic Intelligence Engine for Trading Robot
Integrates multiple free data sources for fundamental analysis and market anticipation
"""

import asyncio
import aiohttp
import logging
import json
import feedparser
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pydantic import BaseModel
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import pytz
import re

logger = logging.getLogger(__name__)

class EconomicEvent(BaseModel):
    """Economic calendar event model"""
    title: str
    country: str
    currency: str
    importance: str  # HIGH, MEDIUM, LOW
    actual: Optional[float] = None
    forecast: Optional[float] = None
    previous: Optional[float] = None
    datetime: datetime
    impact_score: float  # -1 to 1 (negative = bearish, positive = bullish)
    affects_pairs: List[str] = []

class MarketNews(BaseModel):
    """Market news item model"""
    title: str
    summary: str
    source: str
    published: datetime
    sentiment: str  # BULLISH, BEARISH, NEUTRAL
    sentiment_score: float  # -1 to 1
    relevance_score: float  # 0 to 1
    affected_currencies: List[str] = []

class CentralBankAction(BaseModel):
    """Central bank policy/rate information"""
    country: str
    currency: str
    current_rate: float
    next_meeting: Optional[datetime] = None
    expected_change: float = 0.0  # Expected rate change in basis points
    policy_stance: str  # HAWKISH, DOVISH, NEUTRAL
    impact_currencies: List[str] = []

class EconomicDataPoint(BaseModel):
    """Economic indicator data point"""
    indicator: str
    country: str
    currency: str
    value: float
    previous_value: Optional[float] = None
    change_percent: float = 0.0
    importance: str
    timestamp: datetime
    trend: str  # IMPROVING, DETERIORATING, STABLE

class FundamentalAnalysis(BaseModel):
    """Complete fundamental analysis for a currency pair"""
    pair: str
    overall_bias: str  # BULLISH, BEARISH, NEUTRAL
    confidence: float  # 0-1
    
    # Economic factors
    economic_strength_base: float  # -1 to 1
    economic_strength_quote: float  # -1 to 1
    interest_rate_differential: float
    
    # News and events
    upcoming_events: List[EconomicEvent] = []
    recent_news: List[MarketNews] = []
    central_bank_actions: List[CentralBankAction] = []
    
    # Risk assessment
    fundamental_risk_score: float  # 0-10
    news_risk_level: str  # LOW, MEDIUM, HIGH
    
    # Trading recommendation
    should_avoid_trading: bool = False
    reason_to_avoid: Optional[str] = None
    position_size_multiplier: float = 1.0  # 0.5-1.5

class EconomicIntelligenceEngine:
    """Main engine for gathering and analyzing economic data"""
    
    def __init__(self):
        self.session = None
        self.currency_pairs = ["USDJPY", "EURUSD", "GBPUSD"]
        self.currency_mapping = {
            "USD": ["United States", "US", "USA"],
            "EUR": ["European Union", "EU", "Euro", "Eurozone"],
            "JPY": ["Japan", "JP", "Japanese"],
            "GBP": ["United Kingdom", "UK", "Britain", "British"]
        }
        
        # Keywords for sentiment analysis
        self.bullish_keywords = [
            "growth", "rise", "increase", "bullish", "positive", "strong", "boost",
            "rally", "gain", "up", "higher", "optimistic", "expansion", "recovery"
        ]
        
        self.bearish_keywords = [
            "decline", "fall", "decrease", "bearish", "negative", "weak", "drop",
            "crash", "loss", "down", "lower", "pessimistic", "contraction", "recession"
        ]
    
    async def initialize(self):
        """Initialize the async HTTP session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
    
    async def close(self):
        """Close the HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    def analyze_text_sentiment(self, text: str) -> Tuple[float, str]:
        """Analyze sentiment of text using keyword matching"""
        text_lower = text.lower()
        
        bullish_count = sum(1 for word in self.bullish_keywords if word in text_lower)
        bearish_count = sum(1 for word in self.bearish_keywords if word in text_lower)
        
        total_words = len(text.split())
        if total_words == 0:
            return 0.0, "NEUTRAL"
        
        # Calculate sentiment score
        sentiment_score = (bullish_count - bearish_count) / max(total_words * 0.1, 1)
        sentiment_score = max(-1.0, min(1.0, sentiment_score))
        
        # Determine sentiment category
        if sentiment_score > 0.1:
            sentiment = "BULLISH"
        elif sentiment_score < -0.1:
            sentiment = "BEARISH"
        else:
            sentiment = "NEUTRAL"
        
        return sentiment_score, sentiment
    
    def get_currency_from_country(self, country: str) -> Optional[str]:
        """Map country to currency code"""
        country_lower = country.lower()
        for currency, countries in self.currency_mapping.items():
            if any(c.lower() in country_lower for c in countries):
                return currency
        return None
    
    async def fetch_yahoo_finance_news(self) -> List[MarketNews]:
        """Fetch forex and economic news from Yahoo Finance RSS"""
        news_items = []
        
        try:
            # Yahoo Finance forex news RSS
            rss_urls = [
                "https://feeds.finance.yahoo.com/rss/2.0/headline?s=EURUSD=X&region=US&lang=en-US",
                "https://feeds.finance.yahoo.com/rss/2.0/headline?s=USDJPY=X&region=US&lang=en-US",
                "https://feeds.finance.yahoo.com/rss/2.0/headline?s=GBPUSD=X&region=US&lang=en-US"
            ]
            
            for url in rss_urls:
                try:
                    feed = feedparser.parse(url)
                    
                    for entry in feed.entries[:5]:  # Get latest 5 news items
                        sentiment_score, sentiment = self.analyze_text_sentiment(
                            f"{entry.title} {entry.summary}"
                        )
                        
                        # Determine affected currencies
                        affected_currencies = []
                        title_summary = f"{entry.title} {entry.summary}".upper()
                        for currency in ["USD", "EUR", "JPY", "GBP"]:
                            if currency in title_summary:
                                affected_currencies.append(currency)
                        
                        news_item = MarketNews(
                            title=entry.title,
                            summary=entry.summary,
                            source="Yahoo Finance",
                            published=datetime.now(),  # Simplified
                            sentiment=sentiment,
                            sentiment_score=sentiment_score,
                            relevance_score=0.7,  # Default relevance
                            affected_currencies=affected_currencies
                        )
                        
                        news_items.append(news_item)
                        
                except Exception as e:
                    logger.warning(f"Error fetching Yahoo Finance RSS: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error in fetch_yahoo_finance_news: {e}")
        
        return news_items[:10]  # Return top 10 news items
    
    async def fetch_economic_calendar_mock(self) -> List[EconomicEvent]:
        """Mock economic calendar data (simulating Trading Economics/Forex Factory)"""
        
        # Simulate upcoming economic events
        now = datetime.now()
        events = []
        
        # Mock high-impact events for the next 24 hours
        mock_events = [
            {
                "title": "US Non-Farm Payrolls",
                "country": "United States",
                "currency": "USD",
                "importance": "HIGH",
                "forecast": 180000,
                "previous": 175000,
                "hours_ahead": 8,
                "impact_score": 0.7
            },
            {
                "title": "ECB Interest Rate Decision",
                "country": "European Union",
                "currency": "EUR",
                "importance": "HIGH",
                "forecast": 4.25,
                "previous": 4.00,
                "hours_ahead": 12,
                "impact_score": 0.8
            },
            {
                "title": "UK GDP Growth Rate",
                "country": "United Kingdom",
                "currency": "GBP",
                "importance": "HIGH",
                "forecast": 0.2,
                "previous": 0.1,
                "hours_ahead": 18,
                "impact_score": 0.5
            },
            {
                "title": "Japan CPI",
                "country": "Japan",
                "currency": "JPY",
                "importance": "MEDIUM",
                "forecast": 2.8,
                "previous": 2.9,
                "hours_ahead": 6,
                "impact_score": -0.3
            }
        ]
        
        for event_data in mock_events:
            event_time = now + timedelta(hours=event_data["hours_ahead"])
            
            # Determine affected pairs
            currency = event_data["currency"]
            affected_pairs = []
            for pair in self.currency_pairs:
                if currency in pair:
                    affected_pairs.append(pair)
            
            event = EconomicEvent(
                title=event_data["title"],
                country=event_data["country"],
                currency=currency,
                importance=event_data["importance"],
                forecast=event_data["forecast"],
                previous=event_data["previous"],
                datetime=event_time,
                impact_score=event_data["impact_score"],
                affects_pairs=affected_pairs
            )
            
            events.append(event)
        
        return events
    
    async def fetch_central_bank_data_mock(self) -> List[CentralBankAction]:
        """Mock central bank policy data"""
        
        central_banks = [
            {
                "country": "United States",
                "currency": "USD",
                "current_rate": 5.25,
                "next_meeting": datetime.now() + timedelta(days=14),
                "expected_change": 25,  # 25 basis points
                "policy_stance": "HAWKISH"
            },
            {
                "country": "European Union",
                "currency": "EUR",
                "current_rate": 4.00,
                "next_meeting": datetime.now() + timedelta(days=21),
                "expected_change": 0,
                "policy_stance": "NEUTRAL"
            },
            {
                "country": "United Kingdom",
                "currency": "GBP",
                "current_rate": 5.00,
                "next_meeting": datetime.now() + timedelta(days=28),
                "expected_change": -25,
                "policy_stance": "DOVISH"
            },
            {
                "country": "Japan",
                "currency": "JPY",
                "current_rate": -0.10,
                "next_meeting": datetime.now() + timedelta(days=35),
                "expected_change": 0,
                "policy_stance": "DOVISH"
            }
        ]
        
        actions = []
        for cb_data in central_banks:
            # Determine impact currencies
            impact_currencies = []
            for pair in self.currency_pairs:
                if cb_data["currency"] in pair:
                    impact_currencies.append(pair)
            
            action = CentralBankAction(
                country=cb_data["country"],
                currency=cb_data["currency"],
                current_rate=cb_data["current_rate"],
                next_meeting=cb_data["next_meeting"],
                expected_change=cb_data["expected_change"],
                policy_stance=cb_data["policy_stance"],
                impact_currencies=impact_currencies
            )
            
            actions.append(action)
        
        return actions
    
    def calculate_interest_rate_differential(self, base_currency: str, quote_currency: str) -> float:
        """Calculate interest rate differential between two currencies"""
        
        # Mock interest rates (in reality, would fetch from API)
        rates = {
            "USD": 5.25,
            "EUR": 4.00,
            "GBP": 5.00,
            "JPY": -0.10
        }
        
        base_rate = rates.get(base_currency, 0)
        quote_rate = rates.get(quote_currency, 0)
        
        return base_rate - quote_rate
    
    def calculate_economic_strength(self, currency: str) -> float:
        """Calculate economic strength score for a currency"""
        
        # Mock economic indicators (in reality, would fetch from multiple sources)
        economic_data = {
            "USD": {
                "gdp_growth": 2.1,
                "unemployment": 3.9,
                "inflation": 3.2,
                "trade_balance": -68.0  # Billion USD
            },
            "EUR": {
                "gdp_growth": 0.8,
                "unemployment": 6.5,
                "inflation": 2.9,
                "trade_balance": 15.2
            },
            "GBP": {
                "gdp_growth": 0.5,
                "unemployment": 4.2,
                "inflation": 4.1,
                "trade_balance": -12.1
            },
            "JPY": {
                "gdp_growth": 1.2,
                "unemployment": 2.6,
                "inflation": 2.8,
                "trade_balance": 8.7
            }
        }
        
        data = economic_data.get(currency, {})
        if not data:
            return 0.0
        
        # Calculate strength score
        gdp_score = min(data.get("gdp_growth", 0) / 3.0, 1.0)  # Normalize to 0-1
        unemployment_score = max(0, 1 - data.get("unemployment", 5) / 10.0)  # Lower is better
        inflation_score = max(0, 1 - abs(data.get("inflation", 2) - 2.0) / 5.0)  # Target 2%
        trade_score = np.tanh(data.get("trade_balance", 0) / 50.0)  # Normalize trade balance
        
        # Weighted average
        strength = (gdp_score * 0.3 + unemployment_score * 0.25 + 
                   inflation_score * 0.25 + trade_score * 0.2)
        
        return max(-1.0, min(1.0, strength * 2 - 1))  # Scale to -1 to 1
    
    async def analyze_fundamental_data(self, pair: str) -> FundamentalAnalysis:
        """Perform comprehensive fundamental analysis for a currency pair"""
        
        # Extract base and quote currencies
        base_currency = pair[:3]
        quote_currency = pair[3:]
        
        # Gather all data
        upcoming_events = await self.fetch_economic_calendar_mock()
        recent_news = await self.fetch_yahoo_finance_news()
        central_bank_actions = await self.fetch_central_bank_data_mock()
        
        # Filter events relevant to this pair
        relevant_events = [
            event for event in upcoming_events
            if pair in event.affects_pairs or 
            base_currency == event.currency or 
            quote_currency == event.currency
        ]
        
        # Filter news relevant to this pair
        relevant_news = [
            news for news in recent_news
            if base_currency in news.affected_currencies or 
            quote_currency in news.affected_currencies
        ]
        
        # Calculate economic strengths
        base_strength = self.calculate_economic_strength(base_currency)
        quote_strength = self.calculate_economic_strength(quote_currency)
        
        # Calculate interest rate differential
        rate_differential = self.calculate_interest_rate_differential(base_currency, quote_currency)
        
        # Determine overall bias
        strength_bias = base_strength - quote_strength
        rate_bias = np.tanh(rate_differential / 2.0)  # Normalize rate impact
        
        # News sentiment bias
        news_sentiment = 0.0
        if relevant_news:
            news_sentiment = np.mean([news.sentiment_score for news in relevant_news])
        
        # Event impact bias
        event_impact = 0.0
        if relevant_events:
            # Weight events by importance and time proximity
            for event in relevant_events:
                time_weight = max(0, 1 - (event.datetime - datetime.now()).total_seconds() / (24 * 3600))
                importance_weight = {"HIGH": 1.0, "MEDIUM": 0.6, "LOW": 0.3}[event.importance]
                
                currency_multiplier = 1.0 if event.currency == base_currency else -1.0
                event_impact += event.impact_score * time_weight * importance_weight * currency_multiplier
        
        # Combine all factors
        overall_bias_score = (strength_bias * 0.3 + rate_bias * 0.3 + 
                             news_sentiment * 0.2 + event_impact * 0.2)
        
        # Determine bias category
        if overall_bias_score > 0.2:
            overall_bias = "BULLISH"
        elif overall_bias_score < -0.2:
            overall_bias = "BEARISH"
        else:
            overall_bias = "NEUTRAL"
        
        # Calculate confidence
        confidence = min(1.0, abs(overall_bias_score) + 0.3)
        
        # Risk assessment
        high_impact_events = [e for e in relevant_events if e.importance == "HIGH"]
        time_to_next_event = min([
            (event.datetime - datetime.now()).total_seconds() / 3600 
            for event in high_impact_events
        ]) if high_impact_events else 24
        
        # Determine if trading should be avoided
        should_avoid = False
        reason_to_avoid = None
        position_size_multiplier = 1.0
        
        if time_to_next_event < 2:  # High impact event within 2 hours
            should_avoid = True
            reason_to_avoid = f"High impact event in {time_to_next_event:.1f} hours"
        elif len(high_impact_events) > 2:  # Multiple high impact events
            position_size_multiplier = 0.7
            reason_to_avoid = "Multiple high impact events today"
        elif abs(news_sentiment) > 0.7:  # Very strong news sentiment
            position_size_multiplier = 1.2 if confidence > 0.7 else 0.8
        
        # Calculate risk scores
        fundamental_risk_score = min(10, len(high_impact_events) * 2 + abs(news_sentiment) * 5)
        
        if fundamental_risk_score > 7:
            news_risk_level = "HIGH"
        elif fundamental_risk_score > 4:
            news_risk_level = "MEDIUM"
        else:
            news_risk_level = "LOW"
        
        return FundamentalAnalysis(
            pair=pair,
            overall_bias=overall_bias,
            confidence=confidence,
            economic_strength_base=base_strength,
            economic_strength_quote=quote_strength,
            interest_rate_differential=rate_differential,
            upcoming_events=relevant_events,
            recent_news=relevant_news,
            central_bank_actions=central_bank_actions,
            fundamental_risk_score=fundamental_risk_score,
            news_risk_level=news_risk_level,
            should_avoid_trading=should_avoid,
            reason_to_avoid=reason_to_avoid,
            position_size_multiplier=position_size_multiplier
        )

# Global instance
economic_engine = EconomicIntelligenceEngine()