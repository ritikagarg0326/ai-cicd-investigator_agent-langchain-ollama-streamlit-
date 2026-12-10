
from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException


class KubernetesService:

    def __init__(self):
        try:
            config.load_kube_config()

            self.v1 = client.CoreV1Api()

            print("Connected to Kubernetes cluster successfully.")

        except ConfigException as error:
            raise RuntimeError(
                f"Kubernetes configuration error: {error}"
            )

    def get_pods(self, namespace: str):
        try:
            pods = self.v1.list_namespaced_pod(namespace)

            pod_details = []

            for pod in pods.items:
                pod_details.append({
                    "name": pod.metadata.name,
                    "namespace": pod.metadata.namespace,
                    "status": pod.status.phase,
                    "node": pod.spec.node_name,
                    "pod_ip": pod.status.pod_ip
                })

            return pod_details

        except client.exceptions.ApiException as error:
            return {
                "error": f"Failed to retrieve pods: {error.reason}"
            }

    def get_pod_logs(self, namespace: str, pod_name: str):
        try:
            logs = self.v1.read_namespaced_pod_log(
                name=pod_name,
                namespace=namespace,
                tail_lines=200
            )

            return logs

        except client.exceptions.ApiException as error:
            return f"Failed to retrieve pod logs: {error.reason}"

    def get_pod_events(self, namespace: str, pod_name: str):
        try:
            events = self.v1.list_namespaced_event(
                namespace=namespace,
                field_selector=f"involvedObject.name={pod_name}"
            )

            event_details = []

            for event in events.items:
                event_details.append({
                    "type": event.type,
                    "reason": event.reason,
                    "message": event.message,
                    "count": event.count,
                    "last_timestamp": str(event.last_timestamp)
                })

            return event_details

        except client.exceptions.ApiException as error:
            return [{
                "error": f"Failed to retrieve events: {error.reason}"
            }]

    def investigate_pod(self, namespace: str, pod_name: str):

        pods = self.get_pods(namespace)

        if isinstance(pods, dict) and "error" in pods:
            return pods

        pod_details = next(
            (pod for pod in pods if pod["name"] == pod_name),
            None
        )

        if not pod_details:
            return {
                "error": f"Pod {pod_name} not found in namespace {namespace}"
            }

        logs = self.get_pod_logs(namespace, pod_name)

        events = self.get_pod_events(namespace, pod_name)

        return {
            "pod_details": pod_details,
            "logs": logs,
            "events": events
        }
