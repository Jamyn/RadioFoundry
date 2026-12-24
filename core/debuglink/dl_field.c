// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Settings stored by number (see dl_field.h)
#include "debuglink/dl_field.h"

bool dl_field_set(void *s, const dl_field_t *fields, unsigned n, unsigned id, uint32_t v)
{
	if (id >= n) {
		return false;
	}
	const dl_field_t *f = &fields[id];
	void *p = (uint8_t *)s + f->at;

	if (f->max != 0 && v > f->max) {
		return false;
	}
	switch (f->kind) {
	case DL_FIELD_BOOL:
		*(bool *)p = v != 0;
		return true;
	case DL_FIELD_U8:
		*(uint8_t *)p = (uint8_t)v;
		return true;
	case DL_FIELD_U16:
		*(uint16_t *)p = (uint16_t)v;
		return true;
	case DL_FIELD_U32:
		*(uint32_t *)p = v;
		return true;
	default:
		return false;
	}
}
