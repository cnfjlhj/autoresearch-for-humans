#!/usr/bin/env python3
"""
Citation Validation Tool
Validate BibTeX files for accuracy, completeness, and format compliance.
"""

import sys
import re
import requests
import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict

from bibtex_reader import Entry, citation_key_identity, parse

class CitationValidator:
    """Validate BibTeX entries for errors and inconsistencies."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CitationValidator/1.0 (Citation Management Tool)'
        })
        
        # Required fields by entry type
        self.required_fields = {
            'article': ['author', 'title', 'journal', 'year'],
            'book': ['author', 'title', 'publisher', 'year'],  # author OR editor
            'inproceedings': ['author', 'title', 'booktitle', 'year'],
            'incollection': ['author', 'title', 'booktitle', 'publisher', 'year'],
            'phdthesis': ['author', 'title', 'school', 'year'],
            'mastersthesis': ['author', 'title', 'school', 'year'],
            'techreport': ['author', 'title', 'institution', 'year'],
            'misc': ['title', 'year']
        }
        
        # Recommended fields
        self.recommended_fields = {
            'article': ['volume', 'pages', 'doi'],
            'book': ['isbn'],
            'inproceedings': ['pages'],
        }
    
    def parse_bibtex_file(self, filepath: str) -> List[Dict]:
        return [{'type': e.kind, 'key': e.key,
                 'fields': {k: v.strip() for k, v in e.values.items() if v is not None},
                 'unresolved': [k for k, v in e.values.items() if v is None]}
                for e in parse(Path(filepath).read_text(encoding='utf-8')) if isinstance(e, Entry)]
    
    def validate_entry(self, entry: Dict) -> Tuple[List[Dict], List[Dict]]:
        """
        Validate a single BibTeX entry.
        
        Args:
            entry: Entry dictionary
            
        Returns:
            Tuple of (errors, warnings)
        """
        errors = []
        warnings = []
        
        entry_type = entry['type']
        key = entry['key']
        fields = entry['fields']
        if entry_type not in self.required_fields:
            warnings.append({'type': 'unchecked_entry_type', 'severity': 'medium',
                             'message': f'Entry {key}: no required-field rules for @{entry_type}'})
        for name in entry['unresolved']:
            errors.append({'type': 'unresolved_string', 'field': name, 'severity': 'high',
                           'message': f'Entry {key}: cannot verify value of {name} (undefined string)'})
        # Check required fields
        if entry_type in self.required_fields:
            for req_field in self.required_fields[entry_type]:
                if req_field not in fields or not fields[req_field]:
                    # Special case: book can have author OR editor
                    if entry_type == 'book' and req_field == 'author':
                        if 'editor' not in fields or not fields['editor']:
                            errors.append({
                                'type': 'missing_required_field',
                                'field': 'author or editor',
                                'severity': 'high',
                                'message': f'Entry {key}: Missing required field "author" or "editor"'
                            })
                    else:
                        errors.append({
                            'type': 'missing_required_field',
                            'field': req_field,
                            'severity': 'high',
                            'message': f'Entry {key}: Missing required field "{req_field}"'
                        })
        
        # Check recommended fields
        if entry_type in self.recommended_fields:
            for rec_field in self.recommended_fields[entry_type]:
                if rec_field not in fields or not fields[rec_field]:
                    warnings.append({
                        'type': 'missing_recommended_field',
                        'field': rec_field,
                        'severity': 'medium',
                        'message': f'Entry {key}: Missing recommended field "{rec_field}"'
                    })
        
        # Validate year
        if 'year' in fields:
            year = fields['year']
            if not re.match(r'^\d{4}$', year):
                errors.append({
                    'type': 'invalid_year',
                    'field': 'year',
                    'value': year,
                    'severity': 'high',
                    'message': f'Entry {key}: Invalid year format "{year}" (should be 4 digits)'
                })
            elif int(year) < 1600 or int(year) > 2030:
                warnings.append({
                    'type': 'suspicious_year',
                    'field': 'year',
                    'value': year,
                    'severity': 'medium',
                    'message': f'Entry {key}: Suspicious year "{year}" (outside reasonable range)'
                })
        
        # Validate DOI format
        if 'doi' in fields:
            doi = fields['doi']
            if not re.match(r'^10\.\d{4,}/[^\s]+$', doi):
                warnings.append({
                    'type': 'invalid_doi_format',
                    'field': 'doi',
                    'value': doi,
                    'severity': 'medium',
                    'message': f'Entry {key}: Invalid DOI format "{doi}"'
                })
        
        # Check for single hyphen in pages (should be --)
        if 'pages' in fields:
            pages = fields['pages']
            if re.search(r'\d-\d', pages) and '--' not in pages:
                warnings.append({
                    'type': 'page_range_format',
                    'field': 'pages',
                    'value': pages,
                    'severity': 'low',
                    'message': f'Entry {key}: Page range uses single hyphen, should use -- (en-dash)'
                })
        
        # Check author format
        if 'author' in fields:
            author = fields['author']
            if re.search(r'(?<!\\)[;&]', re.sub(r'\{[^{}]*\}', '', author)):
                errors.append({
                    'type': 'invalid_author_format',
                    'field': 'author',
                    'severity': 'high',
                    'message': f'Entry {key}: Authors should be separated by " and ", not ";" or "&"'
                })
        
        return errors, warnings
    
    def verify_doi(self, doi: str) -> str:
        """Check only resolver reachability, not agreement with the cited work."""
        try:
            response = self.session.head(f'https://doi.org/{doi}', timeout=10, allow_redirects=True)
        except requests.RequestException:
            return 'unverified'
        if 200 <= response.status_code < 300:
            return 'resolved'
        if response.status_code in (404, 410):
            return 'not_found'
        return 'unverified'
    
    def detect_duplicates(self, entries: List[Dict]) -> List[Dict]:
        """
        Detect duplicate entries.
        
        Args:
            entries: List of entry dictionaries
            
        Returns:
            List of duplicate groups
        """
        duplicates = []
        
        # Check for duplicate DOIs
        doi_map = defaultdict(list)
        for entry in entries:
            doi = entry['fields'].get('doi', '').strip()
            if doi:
                doi_map[doi].append(entry['key'])
        
        for doi, keys in doi_map.items():
            if len(keys) > 1:
                duplicates.append({
                    'type': 'duplicate_doi',
                    'doi': doi,
                    'entries': keys,
                    'severity': 'high',
                    'message': f'Duplicate DOI {doi} found in entries: {", ".join(keys)}'
                })
        
        # Standard BibTeX treats ASCII key letter case as insignificant.
        key_groups = defaultdict(list)
        for entry in entries:
            key_groups[citation_key_identity(entry['key'])].append(entry['key'])

        for keys in key_groups.values():
            if len(keys) > 1:
                duplicates.append({
                    'type': 'duplicate_key',
                    'key': keys[0],
                    'entries': keys,
                    'count': len(keys),
                    'severity': 'high',
                    'message': f'Citation keys refer to the same BibTeX key: {", ".join(keys)}'
                })
        
        # Check for similar titles (possible duplicates)
        titles = {}
        for entry in entries:
            title = entry['fields'].get('title', '').lower()
            title = re.sub(r'[^\w\s]', '', title)  # Remove punctuation
            title = ' '.join(title.split())  # Normalize whitespace
            
            if title:
                if title in titles:
                    duplicates.append({
                        'type': 'similar_title',
                        'entries': [titles[title], entry['key']],
                        'severity': 'medium',
                        'message': f'Possible duplicate: "{titles[title]}" and "{entry["key"]}" have identical titles'
                    })
                else:
                    titles[title] = entry['key']
        
        return duplicates
    
    def validate_file(self, filepath: str, check_dois: bool = False) -> Dict:
        """
        Validate entire BibTeX file.
        
        Args:
            filepath: Path to BibTeX file
            check_dois: Whether to verify DOIs (slow)
            
        Returns:
            Validation report dictionary
        """
        try:
            entries = self.parse_bibtex_file(filepath)
            if not entries:
                raise ValueError('no bibliography entries')
        except (OSError, ValueError) as exc:
            return {'filepath': str(filepath), 'parse_complete': False, 'total_entries': getattr(exc, 'complete', 0),
                    'valid_entries': 0, 'errors': [{'type': 'input_error', 'severity': 'high', 'message': str(exc)}],
                    'warnings': [], 'duplicates': [], 'doi_checks': [], 'metadata_agreement': 'not_checked'}

        all_errors, all_warnings, doi_checks = [], [], []
        valid = 0
        duplicates = self.detect_duplicates(entries)
        repeated_keys = {citation_key_identity(d['key']) for d in duplicates if d['type'] == 'duplicate_key'}
        for entry in entries:
            key = entry['key']
            errors, warnings = self.validate_entry(entry)
            if citation_key_identity(key) in repeated_keys:
                errors.append({'type': 'duplicate_key', 'severity': 'high', 'message': f'Ambiguous citation key: {key}'})
            doi = entry['fields'].get('doi')
            if check_dois and doi:
                status = self.verify_doi(doi)
                doi_checks.append({'entry': key, 'doi': doi, 'resolution': status})
                if status != 'resolved':
                    errors.append({'type': 'doi_' + status, 'severity': 'high',
                                   'message': f'Entry {key}: DOI resolution {status}: {doi}'})
            valid += not errors
            all_errors.extend(dict(e, entry=key) for e in errors)
            all_warnings.extend(dict(w, entry=key) for w in warnings)

        return {'filepath': str(filepath), 'parse_complete': True, 'total_entries': len(entries),
                'valid_entries': valid, 'errors': all_errors, 'warnings': all_warnings, 'duplicates': duplicates,
                'doi_checks': doi_checks, 'metadata_agreement': 'not_checked'}


def main():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description='Validate BibTeX files for errors and inconsistencies',
        epilog='Example: python validate_citations.py references.bib'
    )
    
    parser.add_argument(
        'file',
        help='BibTeX file to validate'
    )
    
    parser.add_argument(
        '--check-dois',
        action='store_true',
        help='Test DOI resolver reachability (slow); does not compare metadata or verify citation support'
    )
    
    parser.add_argument(
        '--auto-fix',
        action='store_true',
        help='Attempt to auto-fix common issues (not implemented yet)'
    )
    
    parser.add_argument(
        '--report',
        help='New output file for JSON validation report (will not overwrite)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Show detailed output'
    )
    
    parser.add_argument('--json', action='store_true', help='print the full JSON report to stdout')
    args = parser.parse_args()
    if args.auto_fix:
        parser.error('--auto-fix is not implemented; no bibliography changes were made')
    report = CitationValidator().validate_file(args.file, check_dois=args.check_dois)
    if args.report:
        try:
            with open(args.report, 'x', encoding='utf-8') as f:
                json.dump(report, f, indent=2)
        except OSError as exc:
            parser.exit(1, f'cannot create new report: {exc}\n')
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f'Total entries: {report["total_entries"]}\nValid entries (local checks only): {report["valid_entries"]}')
        print(f'Errors: {len(report["errors"])}; warnings: {len(report["warnings"])}; duplicates: {len(report["duplicates"])}')
        print('Metadata agreement and citation support: not checked.')
        for item in report['errors'] + report['duplicates'] + (report['warnings'] if args.verbose else []):
            print(item['message'])
    if report['errors']:
        sys.exit(1)


if __name__ == '__main__':
    main()

