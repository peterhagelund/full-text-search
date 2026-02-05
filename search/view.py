"""
Copyright (C) 2026, Peter Hagelund.
"""

from asyncio import sleep

from nicegui import ui
from sqlalchemy.ext.asyncio import AsyncEngine

from .model import search_people


async def search_page(engine: AsyncEngine):
    """Builds the search view.

    :param engine: The engine.
    :type engine: AsyncEngine
    """

    def update_search_button():
        """Updates the `search` button."""
        if len(criteria_input.value.strip()) > 0 and (person_checkbox.value or skills_checkbox.value):
            search_button.enabled = True
        else:
            search_button.enabled = False

    async def handle_search():
        """Handles `search`."""
        criteria = criteria_input.value.strip()
        if len(criteria) == 0:
            return
        search_on_person = person_checkbox.value
        search_on_skills = skills_checkbox.value
        row_data, sql, plan = await search_people(engine, criteria, search_on_person, search_on_skills)
        if len(row_data) == 0:
            ui.notify('No results for search')
        grid.options['rowData'] = row_data
        label.text = f'Search ({len(row_data)})'
        code_md.content = f'```sql\n{sql}\n```'
        plan_md.content = f'```\n{plan}\n```'
        tabs.value = result_tab

    async def handle_clear():
        """Handles `clear`."""
        criteria_input.value = ''
        person_checkbox.value = True
        skills_checkbox.value = True
        tabs.value = result_tab
        row_data = []
        grid.options['rowData'] = row_data
        code_md.content = 'No SQL To Show'
        plan_md.content = 'No Quey Plan To Show'

    async def handle_copy_sql():
        """Handles `copy` of SQL."""
        ui.notify('SQL Code Copied to Clipboard')
        content = code_md.content
        if content.startswith('```sql\n') and content.endswith('```'):
            content = content[7:-3]
        ui.clipboard.write(content)
        copy_sql_button.icon = 'check'
        await sleep(1.0)
        copy_sql_button.icon = 'content_copy'

    async def handle_copy_plan():
        """Handles `copy` of query plan."""
        content = plan_md.content
        if content.startswith('```\n') and content.endswith('```'):
            content = content[4:-3]
        ui.clipboard.write(content)
        copy_plan_button.icon = 'check'
        ui.notify('Query Plan Copied to Clipboard')
        await sleep(1.0)
        copy_plan_button.icon = 'content_copy'

    with ui.column().classes('w-full h-full'):
        label = ui.label('Search')
        row_data: list[dict] = []
        with ui.card().classes('w-full'):
            with ui.row():
                criteria_input = ui.input('Criteria', placeholder='Enter search criteria', on_change=update_search_button).props('size=80')
                criteria_input.on('keydown.enter', lambda e: handle_search())
                person_checkbox = ui.checkbox('Search on person details', value=True, on_change=update_search_button)
                skills_checkbox = ui.checkbox('Search on skills', value=True, on_change=update_search_button)
            with ui.row():
                search_button = ui.button(icon='search', on_click=handle_search)
                update_search_button()
                ui.button(icon='clear', on_click=handle_clear)
        default_col_def = {
            'resizable': True,
            'flex': 1,
        }
        column_defs = [
            {'headerName': 'Rank', 'field': 'rank', 'minWidth': 80, 'maxWidth': 100},
            {'headerName': 'ID', 'field': 'id', 'minWidth': 30, 'maxWidth': 50},
            {'headerName': 'First Name', 'field': 'first_name', 'minWidth': 100, 'maxWidth': 150},
            {'headerName': 'Last Name', 'field': 'last_name', 'minWidth': 100, 'maxWidth': 150},
            {'headerName': 'Email', 'field': 'email', 'minWidth': 100, 'maxWidth': 200},
            {'headerName': 'Job Title', 'field': 'job_title', 'minWidth': 150, 'maxWidth': 400},
            {'headerName': 'Skills', 'field': 'skills'},
        ]
        options = {
            'defaultColDef': default_col_def,
            'columnDefs': column_defs,
            'rowData': row_data,
            'rowSelection': 'single',
        }
        with ui.tabs().classes('w-full') as tabs:
            result_tab = ui.tab('RESULT')
            sql_tab = ui.tab('SQL')
            plan_tab = ui.tab('QUERY PLAN')
        with ui.tab_panels(tabs, value=result_tab).classes('w-full h-full'):
            with ui.tab_panel(result_tab).classes('h-full'):
                grid = ui.aggrid(options).classes('h-full')
            with ui.tab_panel(sql_tab):
                with ui.row():
                    code_md = ui.markdown('No SQL To Show').classes('nicegui-code overflow-auto')
                    copy_sql_button = ui.button(icon='content_copy', on_click=handle_copy_sql)
            with ui.tab_panel(plan_tab):
                with ui.row():
                    plan_md = ui.markdown('No Query Plan To Show').classes('nicegui-code overflow-auto')
                    copy_plan_button = ui.button(icon='content_copy', on_click=handle_copy_plan)
