"""
Copyright (C) 2026, Peter Hagelund.
"""

from asyncio import sleep
from json import dumps
from typing import cast

from nicegui import ui
from sqlalchemy.ext.asyncio import AsyncEngine

from .model import Methodology, QueryOption, query_people


async def query_page(engine: AsyncEngine):
    """Builds the query view.

    :param engine: The engine.
    :type engine: AsyncEngine
    """

    def update_query_button():
        """Updates the `query` button."""
        for input in [fn_input, ln_input, jt_input]:
            if len(input.value.strip()) > 0:
                query_button.enabled = True
                return
        query_button.enabled = False

    async def handle_query():
        """Handles `query`."""
        query_options: list[QueryOption] = []
        first_name = fn_input.value.strip()
        last_name = ln_input.value.strip()
        job_title = jt_input.value.strip()
        if len(first_name) == 0 and len(last_name) == 0 and len(job_title) == 0:
            return
        if len(first_name) > 0:
            query_option = QueryOption(
                column_name='first_name',
                criteria=first_name,
                methodology=cast(Methodology, fn_meth_radio.value),
                threshold=fn_threshold_number.value,
                case_insensitive=fn_ci_checkbox.value,
                accent_insensitive=fn_ai_checkbox.value,
            )
            query_options.append(query_option)
        if len(last_name) > 0:
            query_option = QueryOption(
                column_name='last_name',
                criteria=last_name,
                methodology=cast(Methodology, ln_meth_radio.value),
                threshold=ln_threshold_number.value,
                case_insensitive=ln_ci_checkbox.value,
                accent_insensitive=ln_ai_checkbox.value,
            )
            query_options.append(query_option)
        if len(job_title) > 0:
            query_option = QueryOption(
                column_name='job_title',
                criteria=job_title,
                methodology=cast(Methodology, jt_meth_radio.value),
                threshold=jt_threshold_number.value,
                case_insensitive=jt_ci_checkbox.value,
                accent_insensitive=jt_ai_checkbox.value,
            )
            query_options.append(query_option)
        try:
            row_data, sql, plan = await query_people(engine, query_options)
            if len(row_data) == 0:
                ui.notify('No results for search')
            grid.options['rowData'] = row_data
            label.text = f'Query ({len(row_data)})'
            code_md.content = f'```sql\n{sql}\n```'
            plan_md.content = f'```\n{plan}\n```'
            tabs.value = result_tab
        except Exception as e:
            with ui.dialog() as dialog, ui.card():
                ui.label(f'Query failed: {e}')
                ui.button('OK', on_click=lambda: dialog.submit('OK'))
            await dialog

    async def handle_clear():
        """Handles `clear`."""
        fn_input.value = ""
        fn_meth_radio.value = Methodology.EXACT
        fn_threshold_number.value = 0.5
        fn_ci_checkbox.value = True
        fn_ai_checkbox.value = True
        ln_input.value = ''
        ln_meth_radio.value = Methodology.EXACT
        ln_threshold_number.value = 0.5
        ln_ci_checkbox.value = True
        ln_ai_checkbox.value = True
        jt_input.value = ''
        jt_meth_radio.value = Methodology.EXACT
        jt_threshold_number.value = 0.5
        jt_ci_checkbox.value = True
        jt_ai_checkbox.value = True
        tabs.value = result_tab
        row_data = []
        grid.options['rowData'] = row_data
        code_md.content = 'No SQL To Show'
        plan_md.content = 'No Query Plan To Show'

    async def handle_copy_sql():
        """Handles `copy` of SQL."""
        content = code_md.content
        if content.startswith('```sql\n') and content.endswith('```'):
            content = content[7:-3]
        ui.run_javascript(f'navigator.clipboard.writeText({dumps(content)})')
        copy_sql_button.icon = 'check'
        ui.notify('SQL Code Copied to Clipboard')
        await sleep(1.0)
        copy_sql_button.icon = 'content_copy'

    async def handle_copy_plan():
        """Handles `copy` of query plan."""
        content = plan_md.content
        if content.startswith('```\n') and content.endswith('```'):
            content = content[4:-3]
        ui.run_javascript(f'navigator.clipboard.writeText({dumps(content)})')
        copy_plan_button.icon = 'check'
        ui.notify('Query Plan Copied to Clipboard')
        await sleep(1.0)
        copy_plan_button.icon = 'content_copy'

    with ui.column().classes('w-full h-full'):
        label = ui.label('Query')
        row_data: list[dict] = []
        with ui.card().classes('w-full'):
            with ui.row():
                fn_input = ui.input('First name', placeholder='Enter query criteria', on_change=update_query_button).props('size=40')
                fn_input.on('keydown.enter', lambda e: handle_query())
                fn_meth_radio = ui.radio({Methodology.EXACT: 'Exact', Methodology.LIKE: 'Like', Methodology.SIMILARITY: 'Similarity'}, value=Methodology.EXACT).props('inline')
                fn_threshold_number = ui.number('Threshold', min=0.0, value=0.5, max=1.0, step=0.05, format='%.2f').classes('w-20')
                fn_threshold_number.bind_enabled_from(fn_meth_radio, 'value', backward=lambda v: v == Methodology.SIMILARITY)
                fn_ci_checkbox = ui.checkbox('Case insensitive', value=True)
                fn_ci_checkbox.bind_enabled_from(fn_meth_radio, 'value', backward=lambda v: v == Methodology.EXACT)
                fn_ai_checkbox = ui.checkbox('Accent insensitive', value=True)
                fn_ai_checkbox.bind_enabled_from(fn_meth_radio, 'value', backward=lambda v: v != Methodology.SIMILARITY)
            with ui.row():
                ln_input = ui.input('Last name', placeholder='Enter query criteria', on_change=update_query_button).props('size=40')
                ln_input.on('keydown.enter', lambda e: handle_query())
                ln_meth_radio = ui.radio({Methodology.EXACT: 'Exact', Methodology.LIKE: 'Like', Methodology.SIMILARITY: 'Similarity'}, value=Methodology.EXACT).props('inline')
                ln_threshold_number = ui.number('Threshold', min=0.0, value=0.5, max=1.0, step=0.05, format='%.2f').classes('w-20')
                ln_threshold_number.bind_enabled_from(ln_meth_radio, 'value', backward=lambda v: v == Methodology.SIMILARITY)
                ln_ci_checkbox = ui.checkbox('Case insensitive', value=True)
                ln_ci_checkbox.bind_enabled_from(ln_meth_radio, 'value', backward=lambda v: v == Methodology.EXACT)
                ln_ai_checkbox = ui.checkbox('Accent insensitive', value=True)
                ln_ai_checkbox.bind_enabled_from(ln_meth_radio, 'value', backward=lambda v: v != Methodology.SIMILARITY)
            with ui.row():
                jt_input = ui.input('Job title', placeholder='Enter query criteria', on_change=update_query_button).props('size=40')
                jt_input.on('keydown.enter', lambda e: handle_query())
                jt_meth_radio = ui.radio({Methodology.EXACT: 'Exact', Methodology.LIKE: 'Like', Methodology.SIMILARITY: 'Similarity'}, value=Methodology.EXACT).props('inline')
                jt_threshold_number = ui.number('Threshold', min=0.0, value=0.5, max=1.0, step=0.05, format='%.2f').classes('w-20')
                jt_threshold_number.bind_enabled_from(jt_meth_radio, 'value', backward=lambda v: v == Methodology.SIMILARITY)
                jt_ci_checkbox = ui.checkbox('Case insensitive', value=True)
                jt_ci_checkbox.bind_enabled_from(jt_meth_radio, 'value', backward=lambda v: v == Methodology.EXACT)
                jt_ai_checkbox = ui.checkbox('Accent insensitive', value=True)
                jt_ai_checkbox.bind_enabled_from(jt_meth_radio, 'value', backward=lambda v: v != Methodology.SIMILARITY)
            with ui.row():
                query_button = ui.button(icon='search', on_click=handle_query)
                update_query_button()
                ui.button(icon='clear', on_click=handle_clear)
        default_col_def = {
            'resizable': True,
            'flex': 1,
        }
        column_defs = [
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
