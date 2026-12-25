# $Id $

# Makefile for Rom24. Works fine on my Debian system.
# You may need to use 'gmake' on BSD systems.

MAKEFLAGS += --no-print-directory
ifneq ($(REAL_MAKE),1)
# run_make will be called once (it's .PHONY target), 
# even if make is called with several targets
%: run_make
	@:

.PHONY: run_make
run_make:
	@$(MAKE) $(MAKECMDGOALS) REAL_MAKE=1; if [ $$? -ne 0 ]; then exit 1; fi

else  # REAL_MAKE defined (actual makefile)
CC = gcc
RM = rm
EXE = rom

WARN ?= 0
ifeq ($(WARN),1)
WARN_FLAGS = -Wall
else
WARN_FLAGS = -w
endif

PROF = -O0 -g -fpermissive -std=gnu99
C_FLAGS = $(PROF) $(WARN_FLAGS) -MMD -MP
L_FLAGS = -O0 -g
LDLIBS = -lcrypt

#IMC2 - Comment out to disable IMC2 support
#IMC = 1

#ifdef IMC
#   C_FLAGS := $(C_FLAGS) -DIMC -DIMCROM
#endif

# Source Files
SRC_FILES := $(wildcard *.c)

# Object and Dependency Files
OBJ_DIR = obj
OBJ_FILES := $(patsubst %.c,$(OBJ_DIR)/%.o,$(SRC_FILES))
DEP_FILES := $(patsubst %.c,$(OBJ_DIR)/%.d,$(SRC_FILES))

.ONESHELL:
$(EXE): $(OBJ_FILES)
	$(CC) $(L_FLAGS) -o $(EXE).new $(OBJ_FILES) $(LDLIBS)
	mv -f $(EXE).new $(EXE)

$(OBJ_DIR):
	mkdir -p $(OBJ_DIR)

$(OBJ_DIR)/%.o: %.c | $(OBJ_DIR)
	$(CC) $(C_FLAGS) -c -o $@ $<

-include $(DEP_FILES)

.PHONY: clean-obj clean new distro
clean-obj:
	$(RM) -f $(OBJ_FILES) $(DEP_FILES) $(EXE).new

clean: clean-obj
	$(RM) -f $(EXE) *~ *.bak *.orig *.rej

new: clean-obj
	@$(MAKE) $(EXE)

distro:
	$(MAKE) clean
	cd ../..
	$(RM) -f log/*.log
	tar zvcf quickmud-`date -I`.tar.gz MUD
endif  # # REAL_MAKE defined (actual makefile)
