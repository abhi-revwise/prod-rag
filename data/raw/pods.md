# Pods

A Pod is the smallest deployable unit in Kubernetes. It represents a single
instance of a running process in your cluster. A Pod encapsulates one or more
containers, storage resources, a unique network IP, and options that govern how
the containers should run.

## Containers in a Pod

Most Pods run a single container, and the Pod acts as a wrapper around that
container. However, a Pod can also run multiple containers that need to work
together and share resources. Containers in the same Pod share the same network
namespace, meaning they can communicate over `localhost`, and they can share
storage volumes.

A common multi-container pattern is the sidecar, where a helper container runs
alongside the main application container to provide supporting features such as
log shipping or a network proxy.

## Lifecycle

Pods are ephemeral. They are not designed to be durable entities. When a Pod is
created, it is scheduled to run on a Node in your cluster. The Pod remains on
that Node until the process terminates, the Pod is deleted, the Pod is evicted
due to a lack of resources, or the Node fails.

If a Node fails, the Pods scheduled to that Node are also lost. Because Pods do
not self-heal, you rarely create Pods directly in production. Instead, you use a
controller such as a Deployment to manage Pods for you, ensuring the desired
number of Pods is always running and rescheduling them when a Node fails.

## Pod IP addresses

Each Pod is assigned a unique IP address. Every container in a Pod shares that
network namespace, including the IP address and network ports. Because Pod IPs
are not stable across restarts, you should not rely on a Pod IP directly; use a
Service to provide a stable endpoint instead.
