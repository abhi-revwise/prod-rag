# Services

A Service is an abstraction that defines a logical set of Pods and a policy by
which to access them. Because Pods are ephemeral and their IP addresses change,
a Service provides a stable network endpoint so that clients can reliably reach
your application. This is how you expose a Pod, or a group of Pods, to network
traffic.

## How a Service finds Pods

A Service selects the Pods it routes to using a label selector. Any Pod whose
labels match the selector becomes an endpoint of the Service. As Pods are created
and destroyed, the set of endpoints updates automatically, so the Service always
points at the currently running Pods without any manual intervention.

The Service is assigned a stable virtual IP address, called the ClusterIP, that
remains constant for the life of the Service. Traffic sent to the ClusterIP is
load balanced across the matching Pods.

## Service types

There are several types of Service, each exposing your application at a different
scope:

- **ClusterIP** is the default. It exposes the Service on an internal IP that is
  only reachable from within the cluster. Use this for internal communication
  between components.
- **NodePort** exposes the Service on a static port on each Node's IP. This makes
  the Service reachable from outside the cluster using `NodeIP:NodePort`.
- **LoadBalancer** provisions an external load balancer from your cloud provider
  and routes external traffic to the Service. This is the standard way to expose
  a Service to the public internet.

## DNS

Kubernetes runs an internal DNS server that gives each Service a DNS name. Other
Pods can reach a Service by that name instead of an IP address, which keeps
configuration stable even as the underlying ClusterIP or Pods change.
