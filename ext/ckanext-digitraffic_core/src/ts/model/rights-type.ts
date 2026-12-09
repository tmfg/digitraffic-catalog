export enum RightsType {
  CONTRACTUAL_ARRANGEMENT = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/contractual-arrangement',
  CONTRACTUAL_ARRANGEMENT_FEE_REQUIRED = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/contractual-arrangement-fee-required',
  CONTRACTUAL_ARRANGEMENT_FREE_OF_CHARGE = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/contractual-arrangement-free-of-charge',
  FEE_REQUIRED = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/fee-required',
  FREE_OF_CHARGE = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/free-of-charge',
  LICENCE_PROVIDED = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/licence-provided',
  LICENCE_PROVIDED_FEE_REQUIRED = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/licence-provided-fee-required',
  LICENCE_PROVIDED_FREE_OF_CHARGE = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/licence-provided-free-of-charge',
  OTHER = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/other',
  ROYALTY_FREE = 'https://w3id.org/mobilitydcat-ap/conditions-for-access-and-usage/royalty-free'
}

export const rightsTypeLabels: Record<RightsType, string> = {
  [RightsType.CONTRACTUAL_ARRANGEMENT]: 'Sopimusjärjestely',
  [RightsType.CONTRACTUAL_ARRANGEMENT_FEE_REQUIRED]: 'Sopimusjärjestely, maksu vaaditaan',
  [RightsType.CONTRACTUAL_ARRANGEMENT_FREE_OF_CHARGE]: 'Sopimusjärjestely, maksuton',
  [RightsType.FEE_REQUIRED]: 'Maksu vaaditaan',
  [RightsType.FREE_OF_CHARGE]: 'Maksuton',
  [RightsType.LICENCE_PROVIDED]: 'Annettu lisenssi',
  [RightsType.LICENCE_PROVIDED_FEE_REQUIRED]: 'Annettu lisenssi, maksu vaaditaan',
  [RightsType.LICENCE_PROVIDED_FREE_OF_CHARGE]: 'Annettu lisenssi, maksuton',
  [RightsType.OTHER]: 'Muu',
  [RightsType.ROYALTY_FREE]: 'Ei tekijänpalkkiota',
};
