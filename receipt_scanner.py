#!/usr/bin/env python3
"""
Receipt OCR Scanner
Scans receipt images, extracts data, and exports to CSV files organized by store.
"""
import os
import sys
import re
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict

import pytesseract
from PIL import Image
import cv2
import numpy as np
import pandas as pd
from dateutil import parser as date_parser

from store_detector import StoreDetector


class ReceiptData:
    """Data structure for storing extracted receipt information."""
    
    def __init__(self, filename: str):
        self.filename = filename
        self.store_name: Optional[str] = None
        self.date: Optional[str] = None
        self.total_amount: Optional[float] = None
        self.subtotal: Optional[float] = None
        self.tax: Optional[float] = None
        self.payment_method: Optional[str] = None
        self.items: List[str] = []
        self.raw_text: str = ""
    
    def to_dict(self) -> Dict:
        """Convert receipt data to dictionary for CSV export."""
        return {
            'filename': self.filename,
            'store_name': self.store_name or 'Unknown',
            'date': self.date or '',
            'total_amount': self.total_amount or 0.0,
            'subtotal': self.subtotal or 0.0,
            'tax': self.tax or 0.0,
            'payment_method': self.payment_method or '',
            'items': ' | '.join(self.items) if self.items else '',
            'raw_text': self.raw_text[:500] if self.raw_text else ''  # Truncate for CSV
        }


class ReceiptScanner:
    """Main receipt scanner class."""
    
    def __init__(self, receipts_dir: str = 'receipts', output_dir: str = 'output'):
        self.receipts_dir = Path(receipts_dir)
        self.output_dir = Path(output_dir)
        self.store_detector = StoreDetector()
        
        # Create directories if they don't exist
        self.receipts_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
        
        # Supported image formats
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    
    def preprocess_image(self, image_path: Path) -> np.ndarray:
        """
        Preprocess image for better OCR accuracy.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Preprocessed image as numpy array
        """
        # Read image
        img = cv2.imread(str(image_path))
        
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding to make text stand out
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh)
        
        return denoised
    
    def extract_text_from_image(self, image_path: Path) -> str:
        """
        Extract text from receipt image using Tesseract OCR.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Extracted text
        """
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            # Convert numpy array to PIL Image
            pil_img = Image.fromarray(processed_img)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(pil_img, config='--psm 6')
            
            return text.strip()
        except Exception as e:
            print(f"Error extracting text from {image_path.name}: {e}")
            return ""
    
    def parse_receipt_data(self, text: str, filename: str) -> ReceiptData:
        """
        Parse receipt data from OCR text.
        
        Args:
            text: OCR extracted text
            filename: Original filename
            
        Returns:
            ReceiptData object with extracted information
        """
        receipt = ReceiptData(filename)
        receipt.raw_text = text
        
        # Detect store
        receipt.store_name = self.store_detector.detect_store(text)
        
        # Extract date
        receipt.date = self._extract_date(text)
        
        # Extract monetary values
        receipt.total_amount = self._extract_total(text)
        receipt.subtotal = self._extract_subtotal(text)
        receipt.tax = self._extract_tax(text)
        
        # Extract payment method
        receipt.payment_method = self._extract_payment_method(text)
        
        # Extract items (basic implementation)
        receipt.items = self._extract_items(text)
        
        return receipt
    
    def _extract_date(self, text: str) -> Optional[str]:
        """Extract date from receipt text."""
        # Common date patterns
        date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            r'\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b',
            r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    # Parse and normalize date
                    parsed_date = date_parser.parse(match.group(0), fuzzy=True)
                    return parsed_date.strftime('%Y-%m-%d')
                except:
                    continue
        
        return None
    
    def _extract_total(self, text: str) -> Optional[float]:
        """Extract total amount from receipt text."""
        # Look for total patterns
        patterns = [
            r'total[:\s]*\$?\s*(\d+\.\d{2})',
            r'amount[:\s]*\$?\s*(\d+\.\d{2})',
            r'balance[:\s]*\$?\s*(\d+\.\d{2})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return float(match.group(1))
                except:
                    continue
        
        return None
    
    def _extract_subtotal(self, text: str) -> Optional[float]:
        """Extract subtotal from receipt text."""
        pattern = r'subtotal[:\s]*\$?\s*(\d+\.\d{2})'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except:
                pass
        return None
    
    def _extract_tax(self, text: str) -> Optional[float]:
        """Extract tax amount from receipt text."""
        pattern = r'tax[:\s]*\$?\s*(\d+\.\d{2})'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except:
                pass
        return None
    
    def _extract_payment_method(self, text: str) -> Optional[str]:
        """Extract payment method from receipt text."""
        payment_methods = {
            'credit': r'\bcredit\b',
            'debit': r'\bdebit\b',
            'cash': r'\bcash\b',
            'visa': r'\bvisa\b',
            'mastercard': r'\bmastercard\b',
            'amex': r'\bamex\b|\bamerican express\b',
            'discover': r'\bdiscover\b',
        }
        
        for method, pattern in payment_methods.items():
            if re.search(pattern, text, re.IGNORECASE):
                return method.title()
        
        return None
    
    def _extract_items(self, text: str) -> List[str]:
        """
        Extract purchased items from receipt text.
        This is a basic implementation - can be improved based on specific receipt formats.
        """
        items = []
        lines = text.split('\n')
        
        # Look for lines that appear to be items (have a price at the end)
        item_pattern = r'^(.+?)\s+\$?\s*(\d+\.\d{2})$'
        
        for line in lines:
            line = line.strip()
            match = re.match(item_pattern, line)
            if match:
                item_name = match.group(1).strip()
                # Filter out common non-item lines
                if not re.search(r'\b(subtotal|total|tax|balance|change|payment)\b', item_name, re.IGNORECASE):
                    items.append(item_name)
        
        return items
    
    def scan_receipts(self) -> Dict[str, List[ReceiptData]]:
        """
        Scan all receipt images in the receipts directory.
        
        Returns:
            Dictionary mapping store names to lists of receipt data
        """
        receipts_by_store = defaultdict(list)
        
        # Find all image files
        image_files = []
        for ext in self.supported_formats:
            image_files.extend(self.receipts_dir.glob(f'*{ext}'))
            image_files.extend(self.receipts_dir.glob(f'*{ext.upper()}'))
        
        if not image_files:
            print(f"No receipt images found in '{self.receipts_dir}' directory.")
            print(f"Supported formats: {', '.join(self.supported_formats)}")
            return receipts_by_store
        
        print(f"Found {len(image_files)} receipt image(s) to process...")
        
        for img_file in image_files:
            print(f"Processing: {img_file.name}...")
            
            # Extract text
            text = self.extract_text_from_image(img_file)
            
            if not text:
                print(f"  Warning: Could not extract text from {img_file.name}")
                continue
            
            # Parse receipt data
            receipt_data = self.parse_receipt_data(text, img_file.name)
            
            # Group by store
            store_key = receipt_data.store_name or 'unknown'
            receipts_by_store[store_key].append(receipt_data)
            
            # Display extracted info
            display_name = self.store_detector.get_store_display_name(receipt_data.store_name)
            print(f"  Store: {display_name}")
            print(f"  Date: {receipt_data.date or 'N/A'}")
            print(f"  Total: ${receipt_data.total_amount or 0.0:.2f}")
            print()
        
        return receipts_by_store
    
    def export_to_csv(self, receipts_by_store: Dict[str, List[ReceiptData]]) -> None:
        """
        Export receipt data to CSV files organized by store.
        
        Args:
            receipts_by_store: Dictionary mapping store names to receipt data
        """
        if not receipts_by_store:
            print("No receipts to export.")
            return
        
        print("Exporting to CSV files...")
        
        for store_name, receipts in receipts_by_store.items():
            # Convert receipts to list of dictionaries
            data = [receipt.to_dict() for receipt in receipts]
            
            # Create DataFrame
            df = pd.DataFrame(data)
            
            # Generate filename
            csv_filename = f"{store_name.lower()}-receipt-data.csv"
            csv_path = self.output_dir / csv_filename
            
            # Export to CSV
            df.to_csv(csv_path, index=False)
            
            display_name = self.store_detector.get_store_display_name(store_name)
            print(f"  Exported {len(receipts)} receipt(s) to: {csv_path}")
        
        print("\nExport complete!")
    
    def run(self) -> None:
        """Run the complete receipt scanning process."""
        print("=" * 60)
        print("Receipt OCR Scanner")
        print("=" * 60)
        print()
        
        # Scan receipts
        receipts_by_store = self.scan_receipts()
        
        if not receipts_by_store:
            return
        
        # Export to CSV
        self.export_to_csv(receipts_by_store)
        
        print("\nSummary:")
        print(f"  Total receipts processed: {sum(len(r) for r in receipts_by_store.values())}")
        print(f"  Stores identified: {len(receipts_by_store)}")
        print(f"  Output directory: {self.output_dir}")


def main():
    """Main entry point."""
    scanner = ReceiptScanner()
    scanner.run()


if __name__ == '__main__':
    main()
