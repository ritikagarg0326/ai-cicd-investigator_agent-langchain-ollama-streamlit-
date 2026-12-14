
from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException


class KubernetesService:

    def __init__(self):
        try:
            config.load_kube_config()
            self.v1 = client.CoreV1Api()
            print("Connected to Kubernetes successfully.")

        except ConfigException as error:
            raise RuntimeError(f"Kubeconfig error: {error}")

    def get_pods(self, namespace):

        try:
            pods = self.v1.list_namespaced_pod(namespace)

            results = []

            for pod in pods.items:

                container_statuses = []

                for container in pod.status.container_statuses or []:
                    state = container.state

                    waiting_reason = (
                        state.waiting.reason
                        if state.waiting else None
                    )

                    terminated_reason = (
                        state.terminated.reason
                        if state.terminated else None
                    )

                    container_statuses.append({
                        "name": container.name,
                        "ready": container.ready,
                        "restart_count": container.restart_count,
                        "waiting_reason": waiting_reason,
                        "terminated_reason": terminated_reason
                    })

                results.append({
                    "name": pod.metadata.name,
                    "namespace": pod.metadata.namespace,
                    "status": pod.status.phase,
                    "node": pod.spec.node_name,
                    "pod_ip": pod.status.pod_ip,
                    "containers": container_statuses
                })

            return results

        except client.exceptions.ApiException as error:
            return {"error": error.reason}

    def get_pod_logs(self, namespace, pod_name, container=None,
                     previous=False):

        try:
            return self.v1.read_namespaced_pod_log(
                name=pod_name,
                namespace=namespace,
                container=container,
                tail_lines=200,
                previous=previous
            )

        except client.exceptions.ApiException as error:
            return f"Log retrieval failed: {error.reason}"

    def get_pod_events(self, namespace, pod_name):

        try:
            events = self.v1.list_namespaced_event(
                namespace=namespace,
                field_selector=f"involvedObject.name={pod_name}"
            )

            return [
                {
                    "type": event.type,
                    "reason": event.reason,
                    "message": event.message,
                    "count": event.count,
                    "last_timestamp": str(
                        event.last_timestamp or event.event_time
                    )
                }
                for event in events.items
            ]

        except client.exceptions.ApiException as error:
            return [{"error": error.reason}]

    def investigate_pod(self, namespace, pod_name):

        pods = self.get_pods(namespace)

        if isinstance(pods, dict):
            return pods

        pod = next(
            (p for p in pods if p["name"] == pod_name),
            None
        )

        if not pod:
            return {"error": f"Pod {pod_name} not found"}

        logs = {}
        previous_logs = {}

        for container in pod["containers"]:

            name = container["name"]

            logs[name] = self.get_pod_logs(
                namespace, pod_name, name
            )

            if container["restart_count"] > 0:
                previous_logs[name] = self.get_pod_logs(
                    namespace, pod_name, name, previous=True
                )

        events = self.get_pod_events(namespace, pod_name)

        return {
            "pod_details": pod,
            "logs": logs,
            "previous_logs": previous_logs,
            "events": events
        }
