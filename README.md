# Kubernetes Service Deployment & Reliability

This project demonstrates Kubernetes reliability mechanisms through
controlled experimentation on a containerized FastAPI microservice
deployed to a local Kind cluster.

The system was intentionally stressed and manipulated to observe:

-   Replica-based high availability
-   Self-healing behavior
-   Liveness and readiness probe separation
-   Resource isolation via CPU limits
-   Real-time observability using Metrics Server

------------------------------------------------------------------------

## Deployment and Baseline State

The application was deployed as a Kubernetes Deployment with 3 replicas
and exposed via a ClusterIP service.

``` bash
kubectl apply -f k8s/
kubectl get pods
kubectl get deploy
kubectl get svc
```

All replicas successfully reached `1/1 Running` state.

![Initial Pod Deployment](screenshots/initial-pod-deployment.png)

The deployment confirms:

-   Desired replicas: 3
-   Available replicas: 3
-   Service successfully created

------------------------------------------------------------------------

## Application Health Validation

The application exposes dedicated endpoints for liveness and readiness
checks.

``` bash
curl http://localhost:8000/health/live
curl http://localhost:8000/health/ready
```

![Live and Ready Curl](screenshots/live-and-ready-curl.png)

Both endpoints returned healthy responses, validating probe integration.

------------------------------------------------------------------------

## Manual Pod Deletion and Replica Self-Healing

To validate Kubernetes reconciliation behavior, a running pod was
manually deleted.

``` bash
kubectl delete pod reliability-app-<pod-id>
```

![Pod Delete Command](screenshots/pod-delete-command.png)

The cluster immediately recreated the pod to maintain the desired
replica count.

``` bash
kubectl get pods -w
```

![Pod Delete Events
Triggered](screenshots/pod-delete-events-triggered.png)

This demonstrates the reconciliation loop maintaining declared state.

------------------------------------------------------------------------

## Crash Simulation and Liveness Recovery

A crash endpoint was triggered to simulate container failure.

``` bash
curl http://localhost:8000/work?mode=crash
```

![Pod Crash Command](screenshots/pod-crash-command.png)

After triggering the crash, the restart count incremented and the
container was automatically recovered.

![Pod Crash Before and
After](screenshots/pod-crash-before-and-after-check.png)

This confirms:

-   Liveness probe detected failure
-   Kubernetes restarted the container
-   Service availability was preserved

------------------------------------------------------------------------

## Resource Configuration and Limits

The Deployment defines explicit CPU and memory requests and limits.

``` yaml
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 256Mi
```

![Pod Describe Limits](screenshots/pod-described-limits-etc.png)

This ensures controlled resource consumption and isolation.

------------------------------------------------------------------------

## Readiness-Based Traffic Control

Readiness was manually disabled to observe traffic removal without
restarting the container.

``` bash
curl -X POST http://localhost:8000/ready/off
```

![Pod Unready Command](screenshots/pod-unready-command.png)

Service endpoints were inspected before and after the readiness change.

![Pod Unready Before and
After](screenshots/pod-unready-before-and-after.png)

Observation:

-   Pod remained Running
-   Pod was removed from service endpoints
-   Traffic routing stopped without container restart

This validates separation between readiness and liveness
responsibilities.

------------------------------------------------------------------------

## Port Forwarding for Controlled Testing

Traffic was tunneled using port-forwarding for controlled load
injection.

``` bash
kubectl port-forward svc/reliability-service 8000:80
```

![Port Forwarding](screenshots/port-forwarding-for-traffic.png)

Note: `kubectl port-forward` establishes a direct tunnel to a single
backend pod, enabling isolated stress testing rather than round-robin
load distribution.

------------------------------------------------------------------------

## Metrics Server and Observability

Metrics Server was installed to enable real-time monitoring.

``` bash
kubectl top nodes
kubectl top pods
```

![Using Metrics Server](screenshots/using-metric-servers-top.png)

This provided visibility into pod-level and node-level resource usage.

------------------------------------------------------------------------

## CPU Stress Testing

A CPU-intensive workload was triggered:

``` powershell
1..20 | ForEach-Object { curl http://localhost:8000/work?mode=cpu }
```

![CPU Burn Triggered](screenshots/cpu-burn-started.png)

The stress test caused a significant spike in CPU utilization for the
targeted pod.

![CPU Burn in One Pod](screenshots/cpu-burn-in-one-pod.png)

Observed behavior:

-   Only the targeted replica experienced elevated CPU
-   CPU usage approached configured limits (~500m)
-   Other replicas remained stable
-   Resource isolation worked as intended

In certain sustained stress cases, liveness probes triggered a restart.

![Pod Restarts After CPU
Burn](screenshots/pod-restarts-after-cpu-burns.png)

This demonstrates interaction between CPU saturation and health probe
timeouts.

------------------------------------------------------------------------

## System State After Stress

After stress testing, pods returned to normal baseline CPU usage.

``` bash
kubectl top pods
```

The cluster remained stable, replicas healthy, and service endpoints
intact.

------------------------------------------------------------------------

## Reliability Concepts Demonstrated

This project validates the following Kubernetes behaviors through
controlled experimentation:

-   Declarative desired state enforcement
-   ReplicaSet-based high availability
-   Automatic container restart on failure
-   Separation of liveness and readiness concerns
-   Dynamic traffic routing based on readiness
-   Resource limit enforcement and CPU throttling
-   Real-time observability via Metrics Server

------------------------------------------------------------------------

## Summary

This exercise demonstrates practical reliability validation rather than
simple deployment.

Pods were deleted, crashed, stressed, and removed from traffic
deliberately to observe Kubernetes reconciliation, probe behavior, and
resource enforcement under load.

The cluster consistently maintained availability and recovered from
induced failures, illustrating core orchestration principles in action.
