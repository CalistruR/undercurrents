"""Mask comparison helpers for validating SST/sea-ice data coverage."""

import numpy as np


def compare_sst_ice_mask(sst, ice):
    """Compare valid-data coverage between SST and sea-ice fields.
    Return dict summarizing overlab between the two masks.
    """

    sst_valid = sst.notnull()

    return {
        "sst_valid_cells": sst_valid.sum().item(),
        "sst_valid_with_ice": (sst_valid & ice.notnull()).sum().item(),
        "sst_valid_without_ice": (sst_valid & ice.isnull()).sum().item(),
    }


def sst_ice_scatter_values(sst, ice):
    """Return flattened, NaN-filtered (ice %, SST) value pairs for scatter validation."""
    valid = sst.notnull() & ice.notnull()

    sst_values = sst.where(valid).values.flatten()
    ice_values = ice.where(valid).values.flatten()

    keep = ~np.isnan(sst_values) & ~np.isnan(ice_values)

    return ice_values[keep] * 100, sst_values[keep]


def cold_floor_ice_check(sst, ice, threshold_pct=35):
    """Check what fraction of coldest-SST cells have ice concentration above threshold_pct."""
    min_sst = sst.min().item()
    cold_mask = sst == min_sst

    ice_at_cold = ice.where(cold_mask).values
    ice_at_cold = ice_at_cold[~np.isnan(ice_at_cold)]

    n_total = len(ice_at_cold)
    n_above = (ice_at_cold >= threshold_pct / 100).sum()

    return {
        "min_sst": min_sst,
        "n_cold_cells_with_ice_data": n_total,
        "n_above_threshold": int(n_above),
        "pct_above_threshold": round(100 * n_above / n_total, 2) if n_total else None,
    }
