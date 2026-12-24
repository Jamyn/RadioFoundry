// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Settings a debug link command stores by number: a table row a number in place of a switch case each
#ifndef DL_FIELD_H
#define DL_FIELD_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum { DL_FIELD_NONE, DL_FIELD_BOOL, DL_FIELD_U8, DL_FIELD_U16, DL_FIELD_U32 } dl_field_kind_t;

typedef struct {
	uint8_t kind;	// dl_field_kind_t; DL_FIELD_NONE (a number left out): refused
	uint8_t at;	// the field's offset
	uint16_t max;	// a larger value is refused; 0: any value, cut to the field's size
} dl_field_t;

// One row, its kind from the field's type (unsigned or bool)
#define DL_FIELD(type, name, max) \
	{ _Generic(((type *)0)->name, bool: DL_FIELD_BOOL, uint8_t: DL_FIELD_U8, uint16_t: DL_FIELD_U16, \
		   uint32_t: DL_FIELD_U32), offsetof(type, name), (max) }

// Field number id of the n in fields: v stored in the struct s. False when there is no such field or v is too large
bool dl_field_set(void *s, const dl_field_t *fields, unsigned n, unsigned id, uint32_t v);

#endif
