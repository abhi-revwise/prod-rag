# Deployments

A Deployment provides declarative updates for Pods and ReplicaSets. You describe
a desired state in a Deployment, and the Deployment controller changes the actual
state to the desired state at a controlled rate. Deployments are the standard way
to run stateless applications on Kubernetes.

## Desired state and ReplicaSets

When you create a Deployment, you specify how many replicas of a Pod you want to
run. The Deployment creates a ReplicaSet, which in turn creates and manages the
Pods. If a Pod is deleted or a Node fails, the ReplicaSet notices that the actual
number of Pods no longer matches the desired count and creates replacement Pods
automatically. This self-healing behavior is why you use a Deployment instead of
creating bare Pods.

## Rolling updates

The main benefit of a Deployment is safe, incremental updates. When you change
the Pod template — for example, to deploy a new container image — the Deployment
performs a rolling update. It gradually replaces old Pods with new ones, ensuring
that a minimum number of Pods remain available throughout the process. This means
you can ship a new version with zero downtime.

You can tune the rollout with `maxSurge`, which controls how many extra Pods can
be created during the update, and `maxUnavailable`, which controls how many Pods
can be unavailable at a time.

## Rollbacks

If a rollout goes wrong, a Deployment keeps a history of previous revisions. You
can roll back to an earlier revision with a single command, and the Deployment
will reverse the rolling update to restore the previous known-good state. This
makes Deployments resilient to bad releases.

## Scaling

You can scale a Deployment up or down by changing the replica count. The
ReplicaSet adjusts the number of running Pods to match. You can also configure a
HorizontalPodAutoscaler to scale the Deployment automatically based on CPU or
custom metrics.
