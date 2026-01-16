# NetBox VLAN and Prefix Creator

A Python tool to automate the creation of VLAN groups, VLANs, and IP prefixes in NetBox using YAML configuration files.

## Features

- Create VLAN groups, VLANs, and IP prefixes from YAML files
- Automatic lookup of related objects (sites, tenants, roles)
- Environment-based configuration for API credentials
- Flexible CLI with selective processing
- Comprehensive error handling and validation

## Requirements

- Python 3.6+
- NetBox instance with API access
- API token with appropriate permissions

## Installation

1. Clone or download this repository

2. Install required Python packages:
```bash
pip install pynetbox python-dotenv pyyaml
```

3. Create your `.env` file:
```bash
cp .env.example .env
```

4. Edit `.env` with your NetBox credentials:
```bash
NETBOX_URL=https://your-netbox-instance.com
NETBOX_TOKEN=your_api_token_here
```

## File Structure

```
.
├── main.py                  # CLI interface
├── netbox_functions.py      # Core functions module
├── .env                     # Your credentials (not in git)
├── .env.example             # Template for credentials
├── vlan_groups.yaml         # VLAN groups configuration
├── vlans.yaml               # VLANs configuration
├── prefixes.yaml            # IP prefixes configuration
└── README.md                # This file
```

## Usage

### Process All YAML Files

Create all VLAN groups, VLANs, and prefixes from default files:
```bash
python main.py --all
```

### Process Specific Types

Create only VLAN groups:
```bash
python main.py --vlan-groups
```

Create only VLANs:
```bash
python main.py --vlans
```

Create only prefixes:
```bash
python main.py --prefixes
```

### Combine Multiple Operations

```bash
python main.py --vlan-groups --vlans
```

### Use Custom YAML Files

Specify custom file paths:
```bash
python main.py --vlan-groups custom_groups.yaml
```

```bash
python main.py --vlans prod_vlans.yaml --prefixes prod_prefixes.yaml
```

### Get Help

```bash
python main.py --help
```

## YAML Configuration

### vlan_groups.yaml

Defines VLAN groups for organizing VLANs:

```yaml
vlan_groups:
  - name: Corporate VLANs
    slug: corporate-vlans
    description: VLANs for corporate network infrastructure
```

### vlans.yaml

Defines VLANs with optional associations:

```yaml
vlans:
  - vid: 10
    name: Management
    status: active
    description: Network management VLAN
    group: corporate-vlans  # References VLAN group slug
    site: main-office       # Optional site slug
    tenant: acme-corp       # Optional tenant slug
    role: management        # Optional role slug
    tags:
      - production
      - critical
```

### prefixes.yaml

Defines IP prefixes with optional VLAN associations:

```yaml
prefixes:
  - prefix: 10.0.10.0/24
    status: active
    description: Management network
    vlan_vid: 10           # Associates with VLAN VID
    site: main-office      # Optional site slug
    is_pool: false         # Whether this is a DHCP pool
    tags:
      - production
```

## Advanced Options

### Status Values

**VLANs:**
- `active` - Currently in use
- `reserved` - Reserved for future use
- `deprecated` - Being phased out

**Prefixes:**
- `active` - Currently in use
- `reserved` - Reserved for future use
- `deprecated` - Being phased out
- `container` - Aggregate/supernet container

### Optional Fields

Both VLANs and prefixes support:
- `site` - Associate with a specific site (by slug)
- `tenant` - Associate with a tenant (by slug)
- `role` - Assign a role (by slug)
- `tags` - List of tags to apply

## Running as a Module

You can also import and use the functions directly:

```python
from netbox_functions import (
    create_vlan_groups_from_yaml,
    create_vlans_from_yaml,
    create_prefixes_from_yaml
)

# Create from custom files
create_vlan_groups_from_yaml("my_groups.yaml")
create_vlans_from_yaml("my_vlans.yaml")
create_prefixes_from_yaml("my_prefixes.yaml")
```

Or run the standalone script:

```bash
python netbox_functions.py
```

## Error Handling

The script includes comprehensive error handling:
- Missing YAML files are reported clearly
- Invalid YAML syntax is caught and reported
- NetBox API errors are displayed with context
- Missing referenced objects (sites, groups, etc.) generate warnings but don't stop execution

## Tips

1. **Order matters**: Create VLAN groups before VLANs that reference them
2. **Use --all carefully**: The `--all` flag processes in the correct order (groups → vlans → prefixes)
3. **Test first**: Start with a small YAML file to test connectivity
4. **Check slugs**: Referenced objects must exist in NetBox or use the exact slug name
5. **Dry run**: Review your YAML files before running against production

## Troubleshooting

**"NETBOX_URL and NETBOX_TOKEN must be set in .env file"**
- Make sure you've created the `.env` file and added your credentials

**"File not found"**
- Check that your YAML files exist in the same directory
- Use absolute paths if running from a different directory

**"Site/Group/Tenant not found" warnings**
- Verify the slug values match exactly what's in NetBox
- Create the referenced objects first, or remove the optional references

**API errors**
- Check your API token has the necessary permissions
- Verify the NetBox URL is correct and accessible
- Check if objects already exist (VIDs and prefixes must be unique)

## License

This tool is provided as-is for use with NetBox.