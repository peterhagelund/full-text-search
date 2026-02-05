"""
Copyright (C) 2026, Peter Hagelund.
"""

from nicegui import ui
from sqlalchemy.ext.asyncio import AsyncEngine

from .model import query_people


@ui.refreshable
async def people_page(engine: AsyncEngine):
    """Builds the people view.

    :param engine: The engine.
    :type engine: AsyncEngine
    """
    with ui.column().classes('w-full h-full'):
        label = ui.label('People')
        if engine is None:
            return
        with ui.row().classes('w-full h-full'):
            spinner = ui.spinner(size='lg')
            row_data = await query_people(engine)
            spinner.visible = False
            label.text = f"People ({len(row_data)})"
            default_col_def = {
                'resizable': True,
                'flex': 1,
            }
            column_defs = [
                {'headerName': 'ID', 'field': 'id', 'minWidth': 50, 'maxWidth': 70},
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
            ui.aggrid(options).classes('w-full h-full')
