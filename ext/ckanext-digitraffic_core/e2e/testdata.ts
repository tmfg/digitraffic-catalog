import {Organization} from "./models/organization";
import type {ContactPoint} from "./models/dataset-info";

export const organization = new Organization(
  "Test organization",
  "Description for the Test organization"
)

/**
 * The organisation contacts the organisation admin adds in set-up; the dataset tests pick them.
 */
export const organizationContacts = {
  minimal: {
    type: 'http://www.w3.org/2006/vcard/ns#Organization',
    fullName: 'Test Organization',
    email: 'org@example.com'
  },
  full: {
    type: 'http://www.w3.org/2006/vcard/ns#Organization',
    fullName: 'Test Customer Service',
    email: 'service@example.com',
    telephone: '+358401234567',
    url: 'https://org.example.com',
    streetAddress: 'Testikatu 1',
    locality: 'Helsinki',
    postalCode: '00100',
    region: 'Uusimaa',
    countryName: 'Suomi'
  },
} satisfies Record<string, ContactPoint>