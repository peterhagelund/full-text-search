"""
Copyright (C) 2026, Peter Hagelund.
"""

from nicegui import ui
from sqlalchemy.ext.asyncio import AsyncEngine

from .model import query_skills


@ui.refreshable
async def skills_page(engine: AsyncEngine):
    """Builds the skill view.

    :param engine: The engine.
    :type engine: AsyncEngine
    """
    with ui.column().classes('w-full h-full'):
        label = ui.label('Skills')
        if engine is None:
            return
        with ui.row().classes('w-full h-full'):
            spinner = ui.spinner(size='lg')
            row_data = await query_skills(engine)
            spinner.visible = False
            label.text = f'Skills ({len(row_data)})'
            default_col_def = {
                'resizable': True,
                'flex': 1,
            }
            column_defs = [
                {'headerName': 'ID', 'field': 'id', 'minWidth': 50, 'maxWidth': 70},
                {'headerName': 'Person ID', 'field': 'person_id', 'minWidth': 90, 'maxWidth': 100},
                {'headerName': 'Value', 'field': 'value', 'minWidth': 150, 'maxWidth': 300},
            ]
            options = {
                'defaultColDef': default_col_def,
                'columnDefs': column_defs,
                'rowData': row_data,
                'rowSelection': 'single',
            }
            ui.aggrid(options).classes('h-full')
