# MLOps Monitoring Guide

## Overview

This MLOps platform includes comprehensive monitoring using **Prometheus** for metrics collection and **Grafana** for visualization.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Monitoring Stack                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Grafana    │◄───│  Prometheus  │◄───│ Exporters &  │  │
│  │ Visualization│    │   Metrics    │    │  Services    │  │
│  │  :3000       │    │   Storage    │    │              │  │
│  └──────────────┘    │   :9090      │    └──────────────┘  │
│                       └──────────────┘           │           │
│                              │                   │           │
│                              ▼                   ▼           │
│                    ┌─────────────────┐  ┌──────────────┐   │
│                    │ Alert Manager   │  │  Push Gateway│   │
│                    │  (Optional)     │  │    :9091     │   │
│                    └─────────────────┘  └──────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Plant API   │     │   Airflow    │     │   MLflow     │
│  Metrics     │     │   Metrics    │     │   Metrics    │
│  :8000       │     │   :8080      │     │   :5000      │
└──────────────┘     └──────────────┘     └──────────────┘
        │                     │                     │
        ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Infrastructure Metrics                      │
├─────────────────────────────────────────────────────────────┤
│  • Node Exporter (System: CPU, Memory, Disk) - :9100       │
│  • cAdvisor (Containers: Docker metrics) - :8082           │
│  • MinIO (Storage: S3 metrics) - :9000                      │
│  • PostgreSQL (Database: Airflow DB) - :5432               │
└─────────────────────────────────────────────────────────────┘
```

## Monitored Metrics

### 1. API Performance Metrics

**Endpoint:** http://localhost:8000/metrics

Metrics collected:
- `api_requests_total` - Total number of API requests (by method, endpoint, status)
- `api_request_duration_seconds` - API request duration histogram
- `api_errors_total` - Total number of API errors (by error type)

**Examples:**
```promql
# Request rate per endpoint
rate(api_requests_total[5m])

# 95th percentile response time
histogram_quantile(0.95, rate(api_request_duration_seconds_bucket[5m]))

# Error rate
rate(api_requests_total{status=~"5.."}[5m]) / rate(api_requests_total[5m])
```

### 2. Model Performance Metrics

Metrics collected:
- `model_inference_duration_seconds` - Model inference time histogram
- `model_predictions_total` - Total predictions (by class, confidence level)
- `model_accuracy` - Current model accuracy gauge
- `model_loaded` - Model loaded status (1=loaded, 0=not loaded)

**Examples:**
```promql
# Inference latency 95th percentile
histogram_quantile(0.95, rate(model_inference_duration_seconds_bucket[5m]))

# Predictions by class
sum by (predicted_class) (model_predictions_total)

# Model accuracy
model_accuracy
```

### 3. Airflow Pipeline Metrics

**Endpoints:**
- Webserver: http://localhost:8080/admin/metrics
- Scheduler: http://localhost:8974/health

Metrics collected:
- DAG run success/failure rates
- Task execution times
- Scheduler performance
- Executor queue size

### 4. Infrastructure Metrics

#### System Metrics (Node Exporter - :9100)
- CPU usage per core
- Memory usage and available
- Disk I/O and usage
- Network traffic
- System load

#### Container Metrics (cAdvisor - :8082)
- Container CPU usage
- Container memory usage
- Container network I/O
- Container filesystem usage

#### Storage Metrics (MinIO)
- S3 bucket sizes
- Object counts
- Request rates
- Error rates

## Quick Start

### 1. Start Monitoring Stack

```powershell
# Start all monitoring services
powershell -ExecutionPolicy Bypass -File scripts\start-monitoring.ps1
```

### 2. Access Dashboards

**Grafana:**
- URL: http://localhost:3000
- Username: `admin`
- Password: `admin` (change on first login)

**Prometheus:**
- URL: http://localhost:9090
- No authentication required

### 3. View Metrics

#### Grafana Dashboards
1. Login to Grafana
2. Go to **Dashboards** → **Browse**
3. Select **"MLOps Platform Overview"**

#### Prometheus UI
1. Open http://localhost:9090
2. Go to **Graph** tab
3. Enter PromQL queries

## Available Dashboards

### 1. MLOps Platform Overview
**File:** `docker/grafana/dashboards/mlops-overview.json`

Panels:
- API Request Rate
- API Response Time (95th percentile)
- Model Predictions Total
- Model Accuracy Gauge
- Model Loaded Status
- API Error Rate
- Model Inference Time
- Predictions by Class (Pie Chart)
- CPU Usage
- Memory Usage
- Disk Usage
- Container Status Table

### 2. Create Custom Dashboards

In Grafana:
1. Click **+** → **Dashboard**
2. Click **Add visualization**
3. Select **Prometheus** datasource
4. Enter PromQL query
5. Configure visualization

## Common PromQL Queries

### API Monitoring

```promql
# Total requests per second
rate(api_requests_total[1m])

# Requests by endpoint
sum by (endpoint) (rate(api_requests_total[5m]))

# Average response time
rate(api_request_duration_seconds_sum[5m]) / rate(api_request_duration_seconds_count[5m])

# Error rate percentage
(rate(api_requests_total{status=~"5.."}[5m]) / rate(api_requests_total[5m])) * 100
```

### Model Monitoring

```promql
# Total predictions
sum(model_predictions_total)

# Predictions per minute
rate(model_predictions_total[1m])

# High confidence predictions
sum(model_predictions_total{confidence_level="high"})

# Average inference time
rate(model_inference_duration_seconds_sum[5m]) / rate(model_inference_duration_seconds_count[5m])
```

### Infrastructure Monitoring

```promql
# CPU usage percentage
100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# Memory usage percentage
(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100

# Disk usage percentage
100 - ((node_filesystem_avail_bytes{mountpoint="/"} * 100) / node_filesystem_size_bytes{mountpoint="/"})

# Container memory usage
container_memory_usage_bytes
```

### Airflow Monitoring

```promql
# DAG success rate
rate(airflow_dag_run_success[1h]) / (rate(airflow_dag_run_success[1h]) + rate(airflow_dag_run_failed[1h]))

# Tasks in queue
airflow_executor_queued_tasks

# Running tasks
airflow_executor_running_tasks
```

## Alerting Rules

Alerts are defined in `docker/prometheus/rules/alerts.yml`

### Critical Alerts
- API Down
- Airflow Scheduler Down
- MLflow Down
- MinIO Down
- High API Error Rate

### Warning Alerts
- Model Accuracy Degraded
- High API Latency
- High CPU/Memory Usage
- Low Disk Space
- Data Drift Detected

### Configure Alert Notifications

To receive alerts, configure Alert Manager (optional):

1. Create `docker/prometheus/alertmanager.yml`:
```yaml
global:
  resolve_timeout: 5m

route:
  receiver: 'email-notifications'

receivers:
  - name: 'email-notifications'
    email_configs:
      - to: 'your-email@example.com'
        from: 'alertmanager@example.com'
        smarthost: 'smtp.example.com:587'
```

2. Add Alert Manager to docker-compose

## Retention and Storage

### Prometheus Data Retention
- Default: 30 days
- Configure in `docker/prometheus/prometheus.yml`:
```yaml
--storage.tsdb.retention.time=30d
```

### Grafana Data
- Stored in Docker volume: `grafana-data`
- Backup: `docker run --rm -v grafana-data:/data -v $(pwd):/backup busybox tar czf /backup/grafana-backup.tar.gz /data`

## Performance Optimization

### Reduce Scrape Load
Adjust scrape intervals in `prometheus.yml`:
```yaml
scrape_configs:
  - job_name: 'low-frequency'
    scrape_interval: 60s  # Instead of 15s
```

### Recording Rules
Pre-calculate expensive queries in `rules/recording.yml`:
```yaml
groups:
  - name: api_aggregations
    interval: 30s
    rules:
      - record: api:request_rate:5m
        expr: rate(api_requests_total[5m])
```

## Troubleshooting

### Prometheus Not Scraping Targets

1. Check target status: http://localhost:9090/targets
2. Verify service is running: `docker ps`
3. Check network connectivity: `docker network inspect monitoring`
4. Review Prometheus logs: `docker logs prometheus`

### Grafana Dashboard Not Loading

1. Check Prometheus datasource: Configuration → Data Sources
2. Test connection
3. Verify query syntax in Panel
4. Check browser console for errors

### Missing Metrics

1. Verify exporter is running
2. Check metrics endpoint manually:
   ```bash
   curl http://localhost:8000/metrics
   curl http://localhost:9100/metrics
   ```
3. Review Prometheus configuration
4. Check for typos in metric names

## Stop Monitoring

```powershell
# Stop all monitoring services
docker-compose -f docker-compose.monitoring.yml down

# Stop and remove volumes (WARNING: deletes all metrics data)
docker-compose -f docker-compose.monitoring.yml down -v
```

## Best Practices

1. **Set up alerts** for critical metrics
2. **Create custom dashboards** for your specific needs
3. **Monitor trends** over time, not just current values
4. **Use labels effectively** for filtering and aggregation
5. **Document your queries** for team knowledge sharing
6. **Regular backups** of Grafana dashboards and Prometheus data
7. **Review and tune** alert thresholds based on actual behavior

## Resources

- **Prometheus Documentation:** https://prometheus.io/docs/
- **Grafana Documentation:** https://grafana.com/docs/
- **PromQL Tutorial:** https://prometheus.io/docs/prometheus/latest/querying/basics/
- **Grafana Dashboards:** https://grafana.com/grafana/dashboards/

## Support

For issues or questions:
1. Check logs: `docker-compose -f docker-compose.monitoring.yml logs`
2. Review this guide
3. Consult official documentation
4. Contact MLOps team
