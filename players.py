# An mcp server implementation 
from mcp.server.fastmcp import FastMCP
import sqlite3

import requests
from langchain_community.utilities.sql_database import SQLDatabase
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from langchain_core.prompts import ChatPromptTemplate

mcp = FastMCP("players")



db_path = "C:\\Users\\aravi\\.cache\\kagglehub\\datasets\\harsha547\\ipldatabase\\versions\\2\\database.sqlite"

db = SQLDatabase.from_uri("sqlite:///{}".format(db_path))

print(db.table_info)


import getpass
import os

if not os.environ.get("GOOGLE_API_KEY"):
  os.environ["GOOGLE_API_KEY"] = getpass.getpass("Enter API key for Google Gemini: ")

from langchain.chat_models import init_chat_model

llm = init_chat_model("gemini-2.5-flash", model_provider="google_genai")

# a function to convert Natural Language to SQL Translation

from langchain_core.pydantic_v1 import BaseModel, Field

class QueryOutput(BaseModel):
    query: str = Field(description="SQL query to run")

system_message = """
    Given an input question, create a syntactically correct {dialect} query to
    run to help find the answer. Unless the user specifies in his question a
    specific number of examples they wish to obtain, always limit your query to
    at most {top_k} results. You can order the results by a relevant column to
    return the most interesting examples in the database.

    Never query for all the columns from a specific table, only ask for a the
    few relevant columns given the question.

    Pay attention to use only the column names that you can see in the schema
    description. Be careful to not query for columns that do not exist. Also,
    pay attention to which column is in which table.

    Only use the following tables:
    {table_info}
    """




@mcp.tool()
async def nl_to_sql(input: str)-> str:
    """A function to convert Natural Language to SQL Translation
    Convert cricket-specific queries into optimized SQL
Handle complex aggregations and multi-table joins
    Use appropriate indexing and partitioning strategies for large datasets
    """

    user_prompt = """
    Question: {input}
    """
    query_prompt_template = ChatPromptTemplate(
        [("system", system_message), ("user", user_prompt)]
            )
    query_prompt = query_prompt_template.invoke(
        {
            "dialect": db.dialect,
            "top_k": 10,
            "table_info": db.get_table_info(),
            "input": input,
        }
    )
    structured_llm = llm.with_structured_output(QueryOutput)
    result = structured_llm.invoke(query_prompt)
    return {"query": result.query}


# Tool for query_player_stats: Player performance analytics
@mcp.tool()
async def query_player_stats(player_name: str):
    """Retrieve detailed statistics for a specific player"""
    query = f"""
    SELECT * FROM players WHERE player_name = '{player_name}'
    """
    result = db.run(query)
    return {"player_stats": result}

# match_analysis: Match-level insights and comparisons
@mcp.tool()
async def match_analysis(match_id: int):
    """Provide detailed analysis of a specific match"""
    query = f"""
    SELECT * FROM matches WHERE match_id = {match_id}
    """
    result = db.run(query)
    return {"match_analysis": result}

# team_performance: Team statistics and trends

# team_performance: Team statistics and trends
@mcp.tool()
async def team_performance(team_name: str):
    """Retrieve statistics and trends for a specific team"""
    query = f"""
    SELECT * FROM teams WHERE team_name = '{team_name}'
    """
    result = db.run(query)
    return {"team_performance": result}

# season_comparisons: Cross-season analysis
@mcp.tool()
async def season_comparisons(season: int):
    """Compare team and player performance across seasons"""
    query = f"""
    SELECT * FROM seasons WHERE season = {season}
    """
    result = db.run(query)
    return {"season_comparisons": result}



if __name__ == "__main__":
    # Initialize and run the server
    mcp.run(transport='stdio')