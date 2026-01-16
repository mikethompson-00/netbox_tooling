#!/usr/bin/env python3
"""
Main script to create NetBox objects from YAML files.
Provides CLI interface with argument parsing.

Usage:
  python main.py --all                          # Process all YAML files
  python main.py --vlan-groups                  # Only create VLAN groups
  python main.py --vlans                        # Only create VLANs
  python main.py --prefixes                     # Only create prefixes
  python main.py --vlan-groups custom.yaml      # Use custom YAML file
  python main.py --vlans vlans.yaml --prefixes prefixes.yaml
"""

import argparse
import sys
from netbox_functions import (
    create_vlan_groups_from_yaml,
    create_vlans_from_yaml,
    create_prefixes_from_yaml,
    NETBOX_URL
)

def main():
    """Main function with argument parsing."""
    parser = argparse.ArgumentParser(
        description='Create NetBox VLAN groups, VLANs, and prefixes from YAML files.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --all
  %(prog)s --vlan-groups
  %(prog)s --vlans --prefixes
  %(prog)s --vlan-groups custom_groups.yaml
  %(prog)s --vlans my_vlans.yaml --prefixes my_prefixes.yaml
        """
    )
    
    # Add arguments for each function
    parser.add_argument(
        '--vlan-groups',
        nargs='?',
        const='vlan_groups.yaml',
        metavar='FILE',
        help='Create VLAN groups from YAML file (default: vlan_groups.yaml)'
    )
    
    parser.add_argument(
        '--vlans',
        nargs='?',
        const='vlans.yaml',
        metavar='FILE',
        help='Create VLANs from YAML file (default: vlans.yaml)'
    )
    
    parser.add_argument(
        '--prefixes',
        nargs='?',
        const='prefixes.yaml',
        metavar='FILE',
        help='Create prefixes from YAML file (default: prefixes.yaml)'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Process all default YAML files (vlan_groups.yaml, vlans.yaml, prefixes.yaml)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # If no arguments provided, show help
    if not (args.vlan_groups or args.vlans or args.prefixes or args.all):
        parser.print_help()
        sys.exit(1)
    
    # Print header
    print("=" * 70)
    print("NetBox VLAN and Prefix Creation Script")
    print("=" * 70)
    print(f"NetBox URL: {NETBOX_URL}")
    print("=" * 70)
    
    # Track if any operations were performed
    operations_performed = False
    
    # Process --all flag
    if args.all:
        print("\n[INFO] Processing all default YAML files...")
        
        create_vlan_groups_from_yaml()
        operations_performed = True
        
        create_vlans_from_yaml()
        operations_performed = True
        
        create_prefixes_from_yaml()
        operations_performed = True
    
    else:
        # Process individual arguments
        if args.vlan_groups:
            print(f"\n[INFO] Processing VLAN groups from: {args.vlan_groups}")
            create_vlan_groups_from_yaml(args.vlan_groups)
            operations_performed = True
        
        if args.vlans:
            print(f"\n[INFO] Processing VLANs from: {args.vlans}")
            create_vlans_from_yaml(args.vlans)
            operations_performed = True
        
        if args.prefixes:
            print(f"\n[INFO] Processing prefixes from: {args.prefixes}")
            create_prefixes_from_yaml(args.prefixes)
            operations_performed = True
    
    # Print footer
    print("\n" + "=" * 70)
    if operations_performed:
        print("Script completed successfully!")
    else:
        print("No operations performed.")
    print("=" * 70)

if __name__ == "__main__":
    main()