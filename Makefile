COMPOSE_FILE ?= docker-compose.local.yml
COMPOSE := docker compose -f $(COMPOSE_FILE)
ARGS ?=

.PHONY: help build up down restart ps logs prune manage shell

help: ## Show available commands
	@echo "Using COMPOSE_FILE=$(COMPOSE_FILE)"
	@awk 'BEGIN {FS = ":.*##"} /^[a-zA-Z0-9_-]+:.*##/ {printf "%-12s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## Build images (ARGS="--no-cache")
	@$(COMPOSE) build $(ARGS)

up: ## Start services (detached)
	@$(COMPOSE) up -d --remove-orphans

down: ## Stop services
	@$(COMPOSE) down

restart: ## Restart services (ARGS="service")
	@$(COMPOSE) restart $(ARGS)

ps: ## List running containers
	@$(COMPOSE) ps

logs: ## Tail logs (ARGS="service")
	@$(COMPOSE) logs -f $(ARGS)

prune: ## Stop services and remove volumes
	@$(COMPOSE) down -v

manage: ## Run Django manage.py (ARGS="migrate")
	@$(COMPOSE) run --rm django python ./manage.py $(ARGS)

shell: ## Open a shell in the Django container
	@$(COMPOSE) run --rm django bash
