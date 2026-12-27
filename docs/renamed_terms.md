# Renamed terms

28 properties of release 0.1.13 have a new name. The old names are kept as deprecated equivalents (`owl:equivalentProperty`). A program that applies OWL reasoning reads data with the old names as they are; without it, replace the old names by the new ones first, because the queries and shapes use the new names only.

| Old name | New name |
|:--|:--|
| core:associatedWith | core:isAssociatedWith |
| core:recordOf | core:isRecordOf |
| gvc:customer | gvc:hasCustomer |
| gvc:dependentActor | gvc:hasDependentActor |
| gvc:flowDestination | gvc:isDestinedForCountry |
| gvc:flowOrigin | gvc:originatesFromCountry |
| gvc:flowProduct | gvc:tradesProduct |
| gvc:priceOf | gvc:isPriceIndexOf |
| gvc:reroutedSupplies | gvc:suppliesViaReroute |
| gvc:supplier | gvc:hasSupplier |
| gvc:suppliesProduct | gvc:hasSuppliedProduct |
| intl:acquired | intl:hasAcquired |
| intl:approximatedByHSCode | intl:isApproximatedByHSCode |
| intl:enactedBy | intl:isEnactedBy |
| intl:exportControlledBy | intl:isExportControlledBy |
| intl:headquarteredIn | intl:isHeadquarteredIn |
| intl:incorporatedIn | intl:isIncorporatedIn |
| intl:jointVentureWith | intl:hasJointVentureWith |
| intl:listAuthority | intl:isIssuedBy |
| intl:listedOrganization | intl:listsOrganization |
| intl:ownedBy | intl:isOwnedBy |
| intl:ownedOrganization | intl:hasOwnedOrganization |
| intl:owner | intl:hasOwner |
| intl:pathEnd | intl:endsAtOrganization |
| intl:pathStart | intl:startsAtEntity |
| intl:strategicAllianceWith | intl:hasStrategicAllianceWith |
| intl:subsidiaryOf | intl:isSubsidiaryOf |
| intl:underSanction | intl:isBasedOnMeasure |
