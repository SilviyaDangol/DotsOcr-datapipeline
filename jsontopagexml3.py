import json
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import List, Dict, Optional, Tuple
import shutil

# TODO: make it output xml-img-pairs and store in the folder of the same name xml-img-pairs instead of new pagexml_output folder

def convert_labelstudio_to_pagexml(labelstudio_json_path: str, output_dir: str, images_dir: str) -> None:
    """
    Convert Label Studio JSON export to PageXML format compatible with DoTOCR.
    Uses 2013 namespace and proper structure that DoTOCR parser expects.
    """

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Load Label Studio JSON data
    with open(labelstudio_json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Process each task (image) in the JSON
    for task in data:
        task_id = task['id']
        full_filename = task['file_upload']

        # Extract original filename by removing the Label Studio prefix
        if '-' in full_filename:
            original_filename = full_filename.split('-', 1)[1]
        else:
            original_filename = full_filename

        # Find the actual image file that matches the original filename
        actual_image_path = find_matching_image(images_dir, original_filename)

        if not actual_image_path:
            print(f"Warning: Could not find image file for {original_filename}")
            continue

        # Get image dimensions
        image_width, image_height = get_image_dimensions(actual_image_path)

        # Create PageXML structure with 2013 namespace that DoTOCR expects
        pcgts = ET.Element("PcGts")
        pcgts.set("xmlns", "http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15")
        pcgts.set("xmlns:xsi", "http://www.w3.org/2001/XMLSchema-instance")
        pcgts.set("xsi:schemaLocation",
                  "http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15 http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15/pagecontent.xsd")

        # Add metadata
        metadata = ET.SubElement(pcgts, "Metadata")
        creator = ET.SubElement(metadata, "Creator")
        creator.text = "Label Studio"
        created = ET.SubElement(metadata, "Created")
        created.text = task['annotations'][0]['created_at']
        last_change = ET.SubElement(metadata, "LastChange")
        last_change.text = task['annotations'][0]['updated_at']

        # Add Page element - TextRegions must be under Page, not PcGts
        page = ET.SubElement(pcgts, "Page")
        page.set("imageFilename", original_filename)
        page.set("imageWidth", str(image_width))
        page.set("imageHeight", str(image_height))

        # Process annotations
        annotation = task['annotations'][0]
        results = annotation['result']

        # Group results by their ID
        grouped_results = {}
        for result in results:
            result_id = result['id']
            if result_id not in grouped_results:
                grouped_results[result_id] = {}
            from_name = result['from_name']
            grouped_results[result_id][from_name] = result

        # Create TextRegion for each annotation group UNDER THE PAGE ELEMENT
        region_id = 1
        for result_id, tools in grouped_results.items():
            if 'bbox' in tools and 'label' in tools and 'transcription' in tools:
                bbox_data = tools['bbox']['value']
                label_data = tools['label']['value']
                text_data = tools['transcription']['value']

                # Convert percentage coordinates to pixels
                x = (bbox_data['x'] / 100) * image_width
                y = (bbox_data['y'] / 100) * image_height
                width = (bbox_data['width'] / 100) * image_width
                height = (bbox_data['height'] / 100) * image_height

                # Create polygon coordinates (clockwise from top-left)
                points = [
                    (x, y),  # top-left
                    (x + width, y),  # top-right
                    (x + width, y + height),  # bottom-right
                    (x, y + height)  # bottom-left
                ]

                # Create TextRegion under Page element (THIS IS CRUCIAL)
                text_region = ET.SubElement(page, "TextRegion")
                text_region.set("id", f"r{region_id}")
                text_region.set("type", label_data['labels'][0])

                # Add coordinates
                coords = ET.SubElement(text_region, "Coords")
                points_str = " ".join([f"{int(p[0])},{int(p[1])}" for p in points])
                coords.set("points", points_str)

                # Add text content
                text_equiv = ET.SubElement(text_region, "TextEquiv")
                unicode_elem = ET.SubElement(text_equiv, "Unicode")
                unicode_elem.text = text_data['text'][0]

                region_id += 1

        # Save the XML file
        xml_filename = os.path.splitext(original_filename)[0] + '.xml'
        xml_path = os.path.join(output_dir, xml_filename)

        # Pretty print the XML
        rough_string = ET.tostring(pcgts, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        pretty_xml = reparsed.toprettyxml(indent="  ")

        # Remove the default XML declaration added by minidom
        pretty_xml = pretty_xml.split('\n', 1)[1]

        with open(xml_path, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write(pretty_xml)

        # Copy the corresponding image file into the same output directory, using the original filename
        try:
            dest_image_path = os.path.join(output_dir, original_filename)
            shutil.copy2(actual_image_path, dest_image_path)
        except Exception as e:
            print(f"Warning: Failed to copy image to pair with XML for {original_filename}: {e}")

        print(f"Created pair: {xml_path}  |  {os.path.join(output_dir, original_filename)}")


def find_matching_image(images_dir: str, original_filename: str) -> Optional[str]:
    """Find the actual image file that matches the original filename."""
    # First, try exact match in the specified directory (non-recursive)
    exact_path = os.path.join(images_dir, original_filename)
    if os.path.isfile(exact_path):
        return exact_path
    
    # If not found, search in subdirectories but only with exact filename match
    for root, dirs, files in os.walk(images_dir):
        if original_filename in files:
            return os.path.join(root, original_filename)
    
    return None


def get_image_dimensions(image_path: str) -> Tuple[int, int]:
    """Get image dimensions using PIL."""
    try:
        from PIL import Image
        with Image.open(image_path) as img:
            return img.width, img.height
    except ImportError:
        # Fallback if PIL is not available
        print("PIL not available. Using default dimensions. Install with: pip install Pillow")
        return 1684, 742  # Default dimensions from your first image
    except Exception as e:
        print(f"Error getting image dimensions for {image_path}: {e}")
        return 1684, 742  # Fallback dimensions


def validate_pagexml_structure(xml_path: str) -> bool:
    """Validate that the generated XML has the correct structure for DoTOCR."""
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()

        # Check if we have the correct namespace
        if not root.tag.endswith('PcGts'):
            print(f"Invalid root element in {xml_path}: {root.tag}")
            return False

        # Check if Page element exists
        page_elem = root.find('.//{http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15}Page')
        if page_elem is None:
            print(f"No Page element found in {xml_path}")
            return False

        # Check if TextRegions exist under Page
        text_regions = page_elem.findall('{http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15}TextRegion')
        if not text_regions:
            print(f"No TextRegion elements found in {xml_path}")
            return False

        print(f"✓ Valid XML structure for {xml_path} with {len(text_regions)} TextRegions")
        return True

    except Exception as e:
        print(f"Error validating {xml_path}: {e}")
        return False


def main():
    # Configuration
    labelstudio_json_path = "json from labelstudio/validation.json"  # Path to your exported JSON
    output_dir = "xml-img-pairs-validation"  # Directory to save XML and paired images for validation
    images_dir = "/run/media/silviya/Storage/new test images for conversion to jsonl"  # Directory where your validation images are located

    # Convert the data
    convert_labelstudio_to_pagexml(labelstudio_json_path, output_dir, images_dir)

    # Validate the generated files
    print("\nValidating generated XML files...")
    for filename in os.listdir(output_dir):
        if filename.endswith('.xml'):
            xml_path = os.path.join(output_dir, filename)
            validate_pagexml_structure(xml_path)

    print("Conversion and validation completed!")


if __name__ == "__main__":
    main()