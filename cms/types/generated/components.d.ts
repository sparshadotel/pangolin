import type { Schema, Struct } from '@strapi/strapi';

export interface SharedFact extends Struct.ComponentSchema {
  collectionName: 'components_shared_facts';
  info: {
    description: 'A label/value pair \u2014 facts bar entries and journey-card meta chips.';
    displayName: 'Fact';
    icon: 'bulletList';
  };
  attributes: {
    label: Schema.Attribute.String &
      Schema.Attribute.Required &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 120;
      }>;
    value: Schema.Attribute.String &
      Schema.Attribute.Required &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 200;
      }>;
  };
}

export interface SharedGalleryImage extends Struct.ComponentSchema {
  collectionName: 'components_shared_gallery_images';
  info: {
    description: 'An image in a destination or journey gallery (remote URL).';
    displayName: 'Gallery image';
    icon: 'picture';
  };
  attributes: {
    alt: Schema.Attribute.String &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 300;
      }>;
    image: Schema.Attribute.String &
      Schema.Attribute.Required &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 600;
      }>;
  };
}

export interface SharedItineraryDay extends Struct.ComponentSchema {
  collectionName: 'components_shared_itinerary_days';
  info: {
    description: 'A day (or range of days) within a journey itinerary.';
    displayName: 'Itinerary day';
    icon: 'calendar';
  };
  attributes: {
    body: Schema.Attribute.Text;
    days_label: Schema.Attribute.String &
      Schema.Attribute.Required &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 60;
      }>;
    title: Schema.Attribute.String &
      Schema.Attribute.Required &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 200;
      }>;
  };
}

export interface SharedListItem extends Struct.ComponentSchema {
  collectionName: 'components_shared_list_items';
  info: {
    description: 'A single short line of text \u2014 at-a-glance points, highlights, inclusions.';
    displayName: 'List item';
    icon: 'bulletList';
  };
  attributes: {
    text: Schema.Attribute.Text & Schema.Attribute.Required;
  };
}

export interface SharedPrinciple extends Struct.ComponentSchema {
  collectionName: 'components_shared_principles';
  info: {
    description: 'A "travel slowly" principle card (mark, title, body).';
    displayName: 'Slow-travel principle';
    icon: 'feather';
  };
  attributes: {
    body: Schema.Attribute.Text;
    mark: Schema.Attribute.String &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 8;
      }>;
    title: Schema.Attribute.String &
      Schema.Attribute.Required &
      Schema.Attribute.SetMinMaxLength<{
        maxLength: 200;
      }>;
  };
}

declare module '@strapi/strapi' {
  export namespace Public {
    export interface ComponentSchemas {
      'shared.fact': SharedFact;
      'shared.gallery-image': SharedGalleryImage;
      'shared.itinerary-day': SharedItineraryDay;
      'shared.list-item': SharedListItem;
      'shared.principle': SharedPrinciple;
    }
  }
}
