"""
Copyright (C) 2026, Peter Hagelund.
"""

from fastapi import Request
from nicegui import Client, ui
from sqlalchemy.ext.asyncio import create_async_engine

from people import people_page
from query import query_page
from search import search_page
from skills import skills_page


@ui.page('/')
async def root_page(client: Client, request: Request):
    """Builds the main apage.

    The main page is the Single-Page App (SPA).

    :param client: The FastAPI client.
    :type client: Client
    :param request: The request from the UI.
    :type request: Request
    """
    client.content.classes('absolute-full')
    # ui.colors(primary="#D9E1E6", secondary="#71ADF1")
    with ui.header(elevated=True).style('background-color: #D3DAE2'):
        ui.label('PostgreSQL Full-Text Search Mule (🫏)')
    with ui.left_drawer().style('background-color: #D3DAE2'):
        with ui.column().classes('w-full'):
            with ui.card().classes('w-full'):
                ui.label('Query scenarios')
                ui.button('QUERY', on_click=lambda: ui.navigate.to('/query'))
            with ui.card().classes('w-full'):
                ui.label('Full-text search scenarios')
                ui.button('SEARCH', on_click=lambda: ui.navigate.to('/search'))
            with ui.card().classes('w-full'):
                ui.label('Show unfiltered list of people')
                ui.button('PEOPLE', on_click=lambda: ui.navigate.to('/people'))
            with ui.card().classes('w-full'):
                ui.label('Show unfiltered list of skills')
                ui.button('SKILLS', on_click=lambda: ui.navigate.to('/skills'))
    ui.sub_pages(
        {
            '/query': lambda: query_page(engine),
            '/search': lambda: search_page(engine),
            '/people': lambda: people_page(engine),
            '/skills': lambda: skills_page(engine),
        },
        show_404=False,
    ).classes('w-full h-full')
    with ui.footer(elevated=True).style('background-color: #D3DAE2'):
        ui.label('Copyright © 2026, Peter Hagelund')


engine = create_async_engine('postgresql+asyncpg://peter@localhost/peter')
ui.run(root_page, title='Full Text Search', host='0.0.0.0', show_welcome_message=False, reload=False)
