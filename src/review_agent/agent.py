import asyncio
import json
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field
from browser_use import Agent, BrowserSession, ChatOpenAI, ChatAnthropic, ChatGroq, ChatOllama, ChatGoogle


class ReviewItem(BaseModel):
	title: Optional[str] = Field(default=None)
	description: Optional[str] = Field(default=None, alias="review")
	date: str
	reviewer_name: Optional[str] = None
	rating: Optional[float] = None
	source: Literal["g2", "capterra", "trustradius", "trustpilot"]
	product: Optional[str] = None


class ReviewsOutput(BaseModel):
	company: str
	source: Literal["g2", "capterra", "trustradius", "trustpilot"]
	start_date: str
	end_date: str
	reviews: list[ReviewItem]


class ScrapeParams(BaseModel):
	company: str
	start_date: str
	end_date: str
	source: Literal["g2", "capterra", "trustradius", "trustpilot"]
	max_steps: int = 25
	model: str = "gpt-4.1-mini"
	provider: Literal["openai", "anthropic", "groq", "ollama", "google"] = "openai"
	headless: bool = True
	allowed_domains: Optional[list[str]] = None

	def validate_dates(self) -> None:
		start = datetime.fromisoformat(self.start_date)
		end = datetime.fromisoformat(self.end_date)
		if start > end:
			raise ValueError("start_date must be <= end_date")


def _build_allowed_domain(source: str, custom: Optional[list[str]] = None) -> list[str]:
	if custom:
		return custom
	if source == "g2":
		return ["*.g2.com", "g2.com", "www.g2.com"]
	if source == "capterra":
		return ["*.capterra.com", "capterra.com", "www.capterra.com"]
	if source == "trustradius":
		return ["*.trustradius.com", "trustradius.com", "www.trustradius.com"]
	if source == "trustpilot":
		return ["*.trustpilot.com", "trustpilot.com", "www.trustpilot.com"]
	return ["*"]


def _build_llm(params: ScrapeParams):
	if params.provider == "openai":
		return ChatOpenAI(model=params.model)
	if params.provider == "anthropic":
		return ChatAnthropic(model=params.model)
	if params.provider == "groq":
		return ChatGroq(model=params.model)
	if params.provider == "ollama":
		return ChatOllama(model=params.model)
	if params.provider == "google":
		return ChatGoogle(model=params.model)
	return ChatOpenAI(model=params.model)


def _build_task(params: ScrapeParams) -> str:
	company = params.company.strip()
	start = params.start_date
	end = params.end_date
	source_name = params.source.upper()
	
	if params.source == "g2":
		seed = f"https://www.g2.com/search?query={company} reviews"
		domain_constraint = "Stay only on g2.com domains."
	elif params.source == "capterra":
		seed = f"https://www.capterra.com/search?search={company}"
		domain_constraint = "Stay only on capterra.com domains."
	elif params.source == "trustradius":
		seed = f"https://www.trustradius.com/search?q={company}"
		domain_constraint = "Stay only on trustradius.com domains."
	else:
		seed = f"https://www.trustpilot.com/search?query={company}"
		domain_constraint = "Stay only on trustpilot.com domains."

	return (
		"You are a time-efficient browsing agent.\n"
		f"Goal: Find product review pages for '{company}' on {source_name} and extract reviews posted between {start} and {end}.\n"
		f"IMPORTANT: {domain_constraint} Work quickly and efficiently.\n"
		"Steps:\n"
		f"1) Open {seed}.\n"
		"2) Click into the correct product/company page.\n"
		"3) Navigate to Reviews section.\n"
		"4) Extract visible reviews that match the date range. If no matches found after 2-3 pages, stop and return what you have.\n"
		"5) Use done action with success=true and ONLY a JSON object:\n"
		"{\"company\": \"{company}\", \"source\": \"{params.source}\", \"start_date\": \"{start}\", \"end_date\": \"{end}\", \"reviews\": [ {{\"title\": string|null, \"review\": string|null, \"date\": string, \"reviewer_name\": string|null, \"rating\": number|null, \"source\": \"{params.source}\", \"product\": string|null }} ] }\n"
		"BE EFFICIENT: Stop early if you find reviews in the date range or if it's clear no reviews exist in that timeframe."
	)


async def scrape_reviews_async(params: ScrapeParams) -> ReviewsOutput:
	params.validate_dates()

	browser = BrowserSession(
		headless=params.headless,
		disable_security=True,
		wait_between_actions=2.0,
	)

	agent = Agent(
		task=_build_task(params),
		llm=_build_llm(params),
		browser=browser,
		use_thinking=True,
		flash_mode=False,
		output_model_schema=ReviewsOutput,
		include_tool_call_examples=False,
		max_failures=3,
		step_timeout=180,
		llm_timeout=150,
		max_actions_per_step=3,
	)

	history = await agent.run(max_steps=params.max_steps)
	final = history.final_result()
	if not final:
		extracted_content = history.extracted_content()
		if extracted_content:
			for content in extracted_content:
				try:
					if '{' in content and '}' in content:
						start = content.find('{')
						end = content.rfind('}') + 1
						json_str = content[start:end]
						data = json.loads(json_str)
						return ReviewsOutput.model_validate(data)
				except:
					continue
		raise RuntimeError("Agent finished without a final JSON result")

	try:
		parsed = ReviewsOutput.model_validate_json(final)
		return parsed
	except Exception:
		data = json.loads(final)
		return ReviewsOutput.model_validate(data)


def scrape_reviews(params: ScrapeParams) -> ReviewsOutput:
	return asyncio.run(scrape_reviews_async(params))
