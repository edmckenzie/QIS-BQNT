"""
Deprecated filesystem compatibility wrappers.

The portable runtime no longer provides local filesystem persistence, path
resolution, or figure export helpers. The functions kept here exist only for one
release cycle to fail clearly for callers that still rely on the removed APIs.
"""

from __future__ import annotations

import functools
import warnings
from enum import Enum
from typing import NamedTuple, Union


class FileData(NamedTuple):
    extension: str
    folder: Union[str, None]


class FileTypes(FileData, Enum):
    FIGURE = FileData(extension=".png", folder="figures")
    PNG = FileData(extension=".PNG", folder="figures")
    EPS = FileData(extension=".eps", folder="figures")
    SVG = FileData(extension=".svg", folder="figures")
    CSV = FileData(extension=".csv", folder="csv")
    FEATHER = FileData(extension=".feather", folder="feather")
    EXCEL = FileData(extension=".xlsx", folder="excel")
    PPTX = FileData(extension=".pptx", folder="pptx")
    WORD = FileData(extension=".docx", folder=None)
    PDF = FileData(extension=".pdf", folder=None)
    TXT = FileData(extension=".txt", folder="txt")
    PARQUET = FileData(extension=".parquet", folder="parquet")
    ZIP = FileData(extension=".zip", folder=None)


def _raise_removed_api(api_name: str) -> None:
    message = (
        f"`qis.file_utils.{api_name}` has been removed from the portable runtime. "
        "Manage persistence and file export outside QIS and pass data directly into "
        "analysis/reporting functions."
    )
    warnings.warn(message, DeprecationWarning, stacklevel=2)
    raise RuntimeError(message)


def _removed(api_name: str):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            _raise_removed_api(api_name)
        return wrapper
    return decorator


@_removed("get_paths")
def get_paths():
    pass


@_removed("get_output_path")
def get_output_path():
    pass


@_removed("get_resource_path")
def get_resource_path():
    pass


@_removed("join_file_name_parts")
def join_file_name_parts(parts):
    pass


@_removed("get_local_file_path")
def get_local_file_path(*args, **kwargs):
    pass


@_removed("timer")
def timer(func):
    pass


@_removed("save_df_to_excel")
def save_df_to_excel(*args, **kwargs):
    pass


@_removed("load_df_from_excel")
def load_df_from_excel(*args, **kwargs):
    pass


@_removed("save_df_dict_to_excel")
def save_df_dict_to_excel(*args, **kwargs):
    pass


@_removed("load_df_dict_from_excel")
def load_df_dict_from_excel(*args, **kwargs):
    pass


@_removed("save_df_to_csv")
def save_df_to_csv(*args, **kwargs):
    pass


@_removed("load_df_from_csv")
def load_df_from_csv(*args, **kwargs):
    pass


@_removed("append_df_to_csv")
def append_df_to_csv(*args, **kwargs):
    pass


@_removed("save_df_dict_to_csv")
def save_df_dict_to_csv(*args, **kwargs):
    pass


@_removed("load_df_dict_from_csv")
def load_df_dict_from_csv(*args, **kwargs):
    pass


@_removed("save_df_to_feather")
def save_df_to_feather(*args, **kwargs):
    pass


@_removed("append_df_to_feather")
def append_df_to_feather(*args, **kwargs):
    pass


@_removed("load_df_from_feather")
def load_df_from_feather(*args, **kwargs):
    pass


@_removed("save_df_dict_to_feather")
def save_df_dict_to_feather(*args, **kwargs):
    pass


@_removed("load_df_dict_from_feather")
def load_df_dict_from_feather(*args, **kwargs):
    pass


@_removed("save_df_to_parquet")
def save_df_to_parquet(*args, **kwargs):
    pass


@_removed("load_df_from_parquet")
def load_df_from_parquet(*args, **kwargs):
    pass


@_removed("save_df_dict_to_parquet")
def save_df_dict_to_parquet(*args, **kwargs):
    pass


@_removed("load_df_dict_from_parquet")
def load_df_dict_from_parquet(*args, **kwargs):
    pass


@_removed("get_pdf_path")
def get_pdf_path(*args, **kwargs):
    pass


@_removed("get_all_folder_files")
def get_all_folder_files(*args, **kwargs):
    pass


@_removed("save_fig")
def save_fig(*args, **kwargs):
    pass


@_removed("save_figs")
def save_figs(*args, **kwargs):
    pass


@_removed("save_figs_to_pdf")
def save_figs_to_pdf(*args, **kwargs):
    pass


def check_df_for_duplicated_columns_index(df):
    duplicated_columns = df.columns[df.columns.duplicated()].tolist()
    if duplicated_columns:
        raise AssertionError(f"Found duplicated column(s): {list(set(duplicated_columns))}")

    duplicated_index = df.index[df.index.duplicated()].tolist()
    if duplicated_index:
        raise AssertionError(f"Found duplicated index value(s): {list(set(duplicated_index))}")
    return True
