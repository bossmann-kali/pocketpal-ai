# TRI Black-Box Deployment Repo

**Version 1.2.0**

A fully autonomous product automation system using TRI (Trust, Reliability, Integrity) Algorithms. This repository provides a complete, deterministic, and audit-tracked deployment framework for TRI Black-Box products.

## 🚀 Quick Start

### Docker Deployment (Recommended)

```bash
# Clone and build
git clone <repository-url>
cd tri_blackbox_full_v1.2
docker build -t tri-blackbox .
docker run -p 8080:8080 tri-blackbox
```

### Local Development

```bash
# Install dependencies
pip install -e .[dev]

# Run deployment
python scripts/deploy_all_products.py

# Start API server
python backend/main.py
```

## 📊 System Overview

### Core Components

- **TRI Calculator**: Computes Trust, Reliability, and Integrity scores
- **Agent Manager**: Manages autonomous agents for strategy, execution, and capital allocation
- **Work Order Store**: In-memory storage with full audit trails
- **Operational Integrity**: System cohesion monitoring and health checks
- **UMA (Unified Metadata Architecture)**: Kenyell metadata logging and governance

### Products Included

1. **Midnight Trap Vault** - Advanced trading strategies and automation
2. **MoneyGPT Prompt Vault** - AI-powered financial prompt engineering
3. **Future Products** - Extensible framework for additional products

## 🎯 Key Features

### Autonomous Operation
- Zero-touch deployment and execution
- Deterministic algorithms with full audit trails
- Real-time TRI scoring and performance monitoring

### Audit & Compliance
- Complete audit logs with Kenyell metadata
- Governance reporting and compliance tracking
- Immutable execution records

### Performance Dashboards
- TRI Heatmap: Real-time TRI scores across all Work Orders
- Agent Performance: Agent metrics and success rates
- Capital Flows: Allocation tracking and optimization
- Output Growth: Compound growth analytics and projections

## 🏗️ Architecture

```
tri_blackbox_full_v1.2/
├── backend/                 # FastAPI application
│   ├── main.py             # API entrypoint
│   ├── config/             # UMA and configuration
│   ├── core/               # Core business logic
│   │   ├── wo/            # Work Order management
│   │   ├── tri/           # TRI algorithms
│   │   ├── agents/        # Agent lifecycle
│   │   ├── evolution/     # Evolution engine
│   │   ├── capital/       # Capital optimization
│   │   └── operational_integrity/  # System monitoring
├── products/               # Product skeletons
├── scripts/                # Deployment automation
├── dashboards/             # HTML dashboards
├── logs/                   # Audit logs
├── tests/                  # Test suites
└── docs/                   # Documentation
```

## 🔧 API Endpoints

- `GET /` - System status and dashboard links
- `GET /health` - Health check with metadata
- `POST /api/deploy` - Deploy all products
- `GET /api/tri-scores` - Current TRI scores
- `GET /api/audit-logs` - Audit logs with Kenyell metadata
- `GET /api/system-cohesion` - Operational integrity metrics
- `GET /dashboard/{name}` - HTML dashboards

## 📈 Dashboards

Access dashboards at:
- TRI Heatmap: `http://localhost:8080/dashboard/tri-heatmap`
- Agent Performance: `http://localhost:8080/dashboard/agent-performance`
- Capital Flows: `http://localhost:8080/dashboard/capital-flows`
- Output Growth: `http://localhost:8080/dashboard/output-growth`

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov=scripts

# Run specific test categories
pytest tests/test_tri.py
pytest tests/test_agents.py
pytest tests/test_operational_integrity.py
```

## 🔐 Security & Compliance

### Kenyell Metadata Integration
All audit logs include:
- Name: Kenyell Marie JordanMiller
- Account Reference: rt125109006 / acc10781216591
- Email: millerkenyell09@gmail.com

### Operational Security
- Zero-trust architecture
- Deterministic execution
- Full audit trail immutability
- Runtime isolation

## 📋 Development

### Adding New Products
1. Create product directory under `products/`
2. Add product configuration to deployment script
3. Update Work Order specifications
4. Test TRI scoring integration

### Extending TRI Algorithms
1. Modify `backend/core/tri/calculator.py`
2. Update weight configurations
3. Add new scoring components
4. Test against existing benchmarks

### Agent Development
1. Extend `AgentType` enum
2. Implement agent logic in `Agent._execute_*_task`
3. Update agent manager initialization
4. Test agent performance metrics

## 🚦 CI/CD

GitHub Actions workflows included:
- **CI**: Testing, linting, TRI scoring validation
- **CD**: Automated Docker build and deployment

## 📚 Documentation

- [Architecture Overview](docs/architecture.md)
- [Deployment Guide](docs/deployment.md)
- [API Reference](docs/api.md)
- [TRI Algorithm Specification](docs/tri_spec.md)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Implement changes with tests
4. Ensure TRI compliance
5. Submit pull request

## 📄 License

This project includes proprietary TRI algorithms and is licensed under commercial terms. See individual product licenses in `products/*/LICENSE.pdf`.

## ⚖️ Compliance

This system is designed for institutional-grade financial infrastructure with full regulatory compliance capabilities.

---

**TRI Black-Box System** - Autonomous Product Automation with TRI Algorithms

*Built for deterministic, auditable, and scalable financial automation.*