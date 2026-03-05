from .src.io import MODULE_CONFIG as CONFIG_IO

NODE_CONFIG = [CONFIG_IO]


def generate_node_mappings(node_config):
    node_class_mappings = {}
    node_display_name_mappings = {}

    for module_config in node_config:
        for node_name, node_info in module_config.items():
            node_class_mappings[node_name] = node_info["class"]
            node_display_name_mappings[node_name] = node_info.get("name", node_info["class"].__name__)

    return node_class_mappings, node_display_name_mappings


NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS = generate_node_mappings(NODE_CONFIG)

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
