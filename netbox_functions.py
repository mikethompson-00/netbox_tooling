#!/usr/bin/env python3
"""
NetBox functions module for creating VLAN groups, VLANs, and prefixes.
Reads configuration from YAML files and uses dotenv for secrets.
Requires: pip install pynetbox python-dotenv pyyaml
"""

import pynetbox
from pynetbox.core.query import RequestError
import yaml
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# NetBox connection configuration from environment variables
NETBOX_URL = os.getenv("NETBOX_URL")
NETBOX_TOKEN = os.getenv("NETBOX_TOKEN")

# Validate required environment variables
if not NETBOX_URL or not NETBOX_TOKEN:
    raise ValueError("NETBOX_URL and NETBOX_TOKEN must be set in .env file")

# Initialize NetBox API connection
nb = pynetbox.api(NETBOX_URL, token=NETBOX_TOKEN)

def load_yaml_file(filepath):
    """Load and parse a YAML file."""
    try:
        with open(filepath, 'r') as f:
            data = yaml.safe_load(f)
        print(f"✓ Loaded YAML file: {filepath}")
        return data
    except FileNotFoundError:
        print(f"✗ File not found: {filepath}")
        return None
    except yaml.YAMLError as e:
        print(f"✗ Error parsing YAML file '{filepath}': {e}")
        return None

def create_vlan_groups_from_yaml(filepath="vlan_groups.yaml"):
    """Create VLAN groups from a YAML file."""
    data = load_yaml_file(filepath)
    if not data or 'vlan_groups' not in data:
        print("No VLAN groups found in YAML file")
        return []
    
    created_groups = []
    print("\n--- Creating VLAN Groups ---")
    
    for group in data['vlan_groups']:
        try:
            vlan_group = nb.ipam.vlan_groups.create(
                name=group['name'],
                slug=group['slug'],
                description=group.get('description', ''),
                scope_type=group.get('scope_type'),
                scope_id=group.get('scope_id')
            )
            print(f"✓ Created VLAN group: {vlan_group.name} (ID: {vlan_group.id})")
            created_groups.append(vlan_group)
        except RequestError as e:
            print(f"✗ Error creating VLAN group '{group['name']}': {e}")
    
    return created_groups

def create_vlans_from_yaml(filepath="vlans.yaml"):
    """Create VLANs from a YAML file."""
    data = load_yaml_file(filepath)
    if not data or 'vlans' not in data:
        print("No VLANs found in YAML file")
        return []
    
    created_vlans = []
    print("\n--- Creating VLANs ---")
    
    for vlan in data['vlans']:
        try:
            vlan_data = {
                "vid": vlan['vid'],
                "name": vlan['name'],
                "status": vlan.get('status', 'active'),
                "description": vlan.get('description', '')
            }
            
            # Handle site lookup by slug if provided
            if 'site' in vlan and vlan['site']:
                site = nb.dcim.sites.get(slug=vlan['site'])
                if site:
                    vlan_data['site'] = site.id
                else:
                    print(f"⚠ Warning: Site '{vlan['site']}' not found for VLAN {vlan['name']}")
            
            # Handle VLAN group lookup by slug if provided
            if 'group' in vlan and vlan['group']:
                group = nb.ipam.vlan_groups.get(slug=vlan['group'])
                if group:
                    vlan_data['group'] = group.id
                else:
                    print(f"⚠ Warning: VLAN group '{vlan['group']}' not found for VLAN {vlan['name']}")
            
            # Handle tenant lookup by slug if provided
            if 'tenant' in vlan and vlan['tenant']:
                tenant = nb.tenancy.tenants.get(slug=vlan['tenant'])
                if tenant:
                    vlan_data['tenant'] = tenant.id
                else:
                    print(f"⚠ Warning: Tenant '{vlan['tenant']}' not found for VLAN {vlan['name']}")
            
            # Handle role lookup by slug if provided
            if 'role' in vlan and vlan['role']:
                role = nb.ipam.roles.get(slug=vlan['role'])
                if role:
                    vlan_data['role'] = role.id
                else:
                    print(f"⚠ Warning: Role '{vlan['role']}' not found for VLAN {vlan['name']}")
            
            # Add tags if provided
            if 'tags' in vlan:
                vlan_data['tags'] = vlan['tags']
            
            vlan_obj = nb.ipam.vlans.create(**vlan_data)
            print(f"✓ Created VLAN: {vlan_obj.name} (VID: {vlan_obj.vid}, ID: {vlan_obj.id})")
            created_vlans.append(vlan_obj)
        except RequestError as e:
            print(f"✗ Error creating VLAN '{vlan['name']}': {e}")
    
    return created_vlans

def create_prefixes_from_yaml(filepath="prefixes.yaml"):
    """Create prefixes from a YAML file."""
    data = load_yaml_file(filepath)
    if not data or 'prefixes' not in data:
        print("No prefixes found in YAML file")
        return []
    
    created_prefixes = []
    print("\n--- Creating Prefixes ---")
    
    for prefix in data['prefixes']:
        try:
            prefix_data = {
                "prefix": prefix['prefix'],
                "status": prefix.get('status', 'active'),
                "description": prefix.get('description', '')
            }
            
            # Handle VLAN lookup by VID if provided
            if 'vlan_vid' in prefix and prefix['vlan_vid']:
                vlan = nb.ipam.vlans.get(vid=prefix['vlan_vid'])
                if vlan:
                    prefix_data['vlan'] = vlan.id
                else:
                    print(f"⚠ Warning: VLAN VID '{prefix['vlan_vid']}' not found for prefix {prefix['prefix']}")
            
            # Handle site lookup by slug if provided
            if 'site' in prefix and prefix['site']:
                site = nb.dcim.sites.get(slug=prefix['site'])
                if site:
                    prefix_data['site'] = site.id
                else:
                    print(f"⚠ Warning: Site '{prefix['site']}' not found for prefix {prefix['prefix']}")
            
            # Handle tenant lookup by slug if provided
            if 'tenant' in prefix and prefix['tenant']:
                tenant = nb.tenancy.tenants.get(slug=prefix['tenant'])
                if tenant:
                    prefix_data['tenant'] = tenant.id
                else:
                    print(f"⚠ Warning: Tenant '{prefix['tenant']}' not found for prefix {prefix['prefix']}")
            
            # Handle role lookup by slug if provided
            if 'role' in prefix and prefix['role']:
                role = nb.ipam.roles.get(slug=prefix['role'])
                if role:
                    prefix_data['role'] = role.id
                else:
                    print(f"⚠ Warning: Role '{prefix['role']}' not found for prefix {prefix['prefix']}")
            
            # Add is_pool flag if provided
            if 'is_pool' in prefix:
                prefix_data['is_pool'] = prefix['is_pool']
            
            # Add tags if provided
            if 'tags' in prefix:
                prefix_data['tags'] = prefix['tags']
            
            prefix_obj = nb.ipam.prefixes.create(**prefix_data)
            print(f"✓ Created prefix: {prefix_obj.prefix} (ID: {prefix_obj.id})")
            created_prefixes.append(prefix_obj)
        except RequestError as e:
            print(f"✗ Error creating prefix '{prefix['prefix']}': {e}")
    
    return created_prefixes

def main():
    """Main function to create VLAN groups, VLANs, and prefixes from YAML files."""
    
    print("=" * 60)
    print("NetBox VLAN and Prefix Creation Script")
    print("=" * 60)
    print(f"NetBox URL: {NETBOX_URL}")
    print("=" * 60)
    
    # Create VLAN groups
    create_vlan_groups_from_yaml("vlan_groups.yaml")
    
    # Create VLANs
    create_vlans_from_yaml("vlans.yaml")
    
    # Create prefixes
    create_prefixes_from_yaml("prefixes.yaml")
    
    print("\n" + "=" * 60)
    print("Script completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()