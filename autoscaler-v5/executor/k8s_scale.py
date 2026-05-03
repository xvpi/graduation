from __future__ import annotations
from kubernetes import client, config
from kubernetes.client.rest import ApiException


class K8sScaler:
    def __init__(self, namespace: str):
        self.namespace = namespace

        try:
            config.load_incluster_config()
        except Exception:
            config.load_kube_config()

        self.apps_api = client.AppsV1Api()

    def get_current_replicas(self, deployment_name: str) -> int:
        dep = self.apps_api.read_namespaced_deployment(
            name=deployment_name,
            namespace=self.namespace
        )
        return dep.spec.replicas or 0

    def scale_deployment(self, deployment_name: str, replicas: int) -> None:
        body = {
            "spec": {
                "replicas": replicas
            }
        }
        try:
            self.apps_api.patch_namespaced_deployment_scale(
                name=deployment_name,
                namespace=self.namespace,
                body=body
            )
        except ApiException as e:
            raise RuntimeError(
                f"Failed to scale deployment {deployment_name} "
                f"in namespace {self.namespace}: {e}"
            ) from e