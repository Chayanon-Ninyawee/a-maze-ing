PYTHON		= python3
VENV		= .venv
VENV_BIN	= $(VENV)/bin
CONFIG		= config.txt
MAIN		= a_maze_ing.py

MLX_REPO	= https://github.com/codam-coding-college/MLX42.git
MLX_TAG		= v2.4.2
MLX_DIR		= MLX42
MLX_LIB		= $(MLX_DIR)/build/libmlx42.so

MYPY_FLAGS	= --warn-return-any --warn-unused-ignores --ignore-missing-imports \
			  --disallow-untyped-defs --check-untyped-defs

all: install

# Development tools in a virtual environment, then the MLX42 library
install: $(VENV_BIN)/flake8 mlx

# Reinstalled when requirements.txt changes
$(VENV_BIN)/flake8: requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(VENV_BIN)/pip install --upgrade pip
	$(VENV_BIN)/pip install -r requirements.txt
	touch $@

# MLX42 is cloned and built as a shared library, loaded with ctypes
mlx: $(MLX_LIB)

$(MLX_LIB):
	@if [ ! -d $(MLX_DIR) ]; then git clone --depth 1 --branch $(MLX_TAG) $(MLX_REPO) $(MLX_DIR); fi
	cmake -S $(MLX_DIR) -B $(MLX_DIR)/build -DBUILD_SHARED_LIBS=ON
	cmake --build $(MLX_DIR)/build --parallel

run: $(MLX_LIB)
	$(PYTHON) $(MAIN) $(CONFIG)

debug: $(MLX_LIB)
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	find . -path ./$(VENV) -prune -o -path ./$(MLX_DIR) -prune \
		-o -name __pycache__ -type d -exec rm -rf {} +
	rm -rf .mypy_cache build dist *.egg-info

fclean: clean
	rm -rf $(VENV) $(MLX_DIR)

# The reusable mazegen package, built at the repo root as the subject asks
package: $(VENV_BIN)/flake8
	$(VENV_BIN)/python -m build --wheel --outdir .

lint:
	$(VENV_BIN)/flake8 .
	$(VENV_BIN)/mypy . $(MYPY_FLAGS)

lint-strict:
	$(VENV_BIN)/flake8 .
	$(VENV_BIN)/mypy . --strict

.PHONY: all install mlx package run debug clean fclean lint lint-strict
