# Terms

176 terms in use. The definitions are those of the ontology files.

## core

**core:Component** (class; subclass of: core:Product)  
Semiconductor components and memory (HS 8541, 8542). Subclass of Product.

**core:Country** (class; subclass of: core:Entity)  
Country or territory, including every destination named in the Commerce Country Chart (for example Macau or Aruba). Canonical identifier: ISO 3166-1 alpha-3, or XKX for Kosovo, which has no ISO code.

**core:Entity** (class; subclass of: owl:Thing)  
Top-level class of every first-class individual in the knowledge graph.

**core:Equipment** (class; subclass of: core:Product)  
Semiconductor manufacturing equipment (HS 8486). Subclass of Product.

**core:Event** (class; subclass of: core:Entity)  
Occurrence with a time point or interval; specialized by the international relations module as GeopoliticalEvent.

**core:Identifier** (class; subclass of: core:Entity)  
An identifier issued by a standard registry. It is raised to an individual rather than left as a value, so that identity inference runs over an object property rather than a data property and stays within OWL 2 DL.

**core:Location** (class; subclass of: core:Entity)  
Geographic location (facility, port, coordinates); basis for GIS spatial joins.

**core:Material** (class; subclass of: core:Product)  
Semiconductor materials (HS 2804, 2811, 3707). Subclass of Product.

**core:Organization** (class; subclass of: core:Entity, http://www.w3.org/ns/org:Organization)  
Legal person, firm or institution. The canonical identifier is the LEI (GLEIF, ISO 17442) where one exists; otherwise the pair of jurisdiction and registration number; failing both, a curation key marked as provisional through core:identifierStatus. A name is not an identity criterion.

**core:Person** (class; subclass of: core:Entity)  
A natural person. Used when the defendant or respondent of an enforcement case, the exporter, intermediary or end user of an export route, the supplier or customer of a supply relation, an owner of equity or a listed party is an individual rather than a legal entity. No standard identifier exists, so a curation key serves as a provisional identifier (core:identifierStatus provisional). The name is not an identity criterion.

**core:Policy** (class; subclass of: core:Entity)  
Statute or measure of a government or international body; specialized by the international relations module.

**core:Product** (class; subclass of: core:Entity)  
HS commodity in trade statistics (a position in the commodity classification: two-digit chapter, four-digit heading, six-digit subheading). canonical_id = HS<edition>:<code> (for example HS17:854231; one node per HS edition). Not a direct object of legal control; designated items are represented by intl:ControlledItem.

**core:Record** (class; subclass of: core:Entity, http://www.w3.org/ns/prov:Entity)  
A data record left by one source about some domain object. Collection date, source, tier, license and the PROV lineage attach here rather than to the object itself.

**core:SourceCoverage** (class; subclass of: core:Entity)  
Record of the period for which a source was collected and of how many records it holds. Few records inside the period mean that the source holds few, not that the source was not searched.

**core:TemporalScope** (class; subclass of: core:Entity, http://www.w3.org/2006/time:TemporalEntity)  
Reification node expressing a validity interval (valid-time start and end).

**core:alternateId** (datatype property; subject: core:Entity; object: xsd:string)  
Secondary identifier that is not the canonical one. It preserves the source key from before a merge so that provenance remains traceable, and it is not used to decide identity.

**core:canonicalId** (datatype property; subject: core:Entity; object: xsd:string)  
Canonical identifier of an entity (the generic slot for the canonical-identifier scheme).

**core:collectedDate** (datatype property; object: xsd:date)  
Date the record was collected; reproducibility and lineage tag.

**core:confidence** (datatype property; object: xsd:decimal)  
Confidence of the record or triple, from 0 to 1. The ontology sets no cut-off.

**core:correspondsToHSCode** (object property; subject: core:Product; object: core:Product)  
The HS2017 commodity to which an HS2022 commodity corresponds in the UNSD 'HS2022 to HS2017' correlation table (both six-digit subheadings). The relationship type is recorded in intl:correspondenceRelationship (1:1, 1:n, n:1, n:n) and the edition of the correlation table in core:source. Subproperty of skos:mappingRelation.

**core:coverageEnd** (datatype property; subject: core:SourceCoverage; object: xsd:gYear)  
End year of the period for which the source was collected.

**core:coverageStart** (datatype property; subject: core:SourceCoverage; object: xsd:gYear)  
Start year of the period for which the source was collected.

**core:declaresCoverage** (object property; subject: core:Entity; object: core:SourceCoverage)  
Links a dataset or module to its per-source coverage declaration.

**core:endYear** (datatype property; object: xsd:gYear)  
End year of the relation.

**core:evidenceType** (datatype property; object: xsd:string)  
Distinguishes observed from inferred evidence; uncertainty tag.

**core:hasBroaderHSCode** (object property; subject: core:Product; object: core:Product)  
The HS commodity one level above, to which an HS commodity belongs (for example subheading 854231 -> heading 8542). The tail's hsCode equals the leading digits of the head's hsCode and has fewer digits. It is determined by the leading digits of the code within the same HS edition (head and tail have the same hsVersion). Subproperty of skos:broader.

**core:hasIdentifier** (object property; subject: core:Entity; object: core:Identifier)  
The standard identifier an entity bears. The property is inverse functional, so two entities pointing at the same identifier individual are the same entity. This axis is the logical warrant for the cross-domain join.

**core:hasTemporalScope** (object property; subject: core:Entity; object: core:TemporalScope)  
Links an entity or relation to its validity interval.

**core:hsCode** (datatype property; subject: core:Product; object: xsd:string)  
WCO HS code; canonical product identifier (six digits, HS10 where finer).

**core:identifierScheme** (datatype property; subject: core:Identifier; object: xsd:string)  
The registry scheme that issued the identifier (LEI, ISO 3166-1 alpha-3, HS, Wikidata).

**core:identifierStatus** (datatype property; subject: core:Entity; object: xsd:string)  
Warrant of the canonical identifier: authoritative for a standard register (LEI, ISO, HS), provisional for a curation key where no standard identifier exists.

**core:identifierValue** (datatype property; subject: core:Identifier; object: xsd:string)  
The string value of the identifier. The pair of scheme and value determines the identifier individual.

**core:isAssociatedWith** (object property; subject: core:Event or core:Policy; object: core:Event or core:Policy)  
Documented association between a geopolitical event and a policy (sanction, export control, trade measure). Symmetric; carries no causal claim. Example: linking a policy event with the sanction that accompanied it.

**core:isRecordOf** (object property; subject: core:Record; object: core:Entity)  
The domain object this record states something about.

**core:isoAlpha3** (datatype property; subject: core:Country; object: xsd:string)  
ISO 3166-1 alpha-3 country code (KOR, USA, CHN, JPN, NLD); canonical identifier.

**core:label** (datatype property; subject: core:Entity; object: xsd:string)  
Display name of the entity (including the source surface form).

**core:lei** (datatype property; subject: core:Organization; object: xsd:string)  
GLEIF Legal Entity Identifier (ISO 17442, 20 characters); canonical firm identifier.

**core:observedCount** (datatype property; subject: core:SourceCoverage; object: xsd:integer)  
Number of records found in the source for the coverage period. A low number or zero means that the source was searched and holds few or no records. It does not show that nothing exists outside the source.

**core:organizationType** (datatype property; subject: core:Organization; object: xsd:string)  
Type of organization. Values are schema.org Organization subtype names as written (https://schema.org/Organization, More specific Types): Corporation | GovernmentOrganization | NGO | ResearchOrganization | EducationalOrganization, or Undetermined. State-owned enterprises are Corporation; ownership is expressed separately. Firm-only analyses use Corporation and count undetermined separately.

**core:organizationTypeBasis** (datatype property; subject: core:Organization; object: xsd:string)  
Where core:organizationType was decided: the stage and its evidence (GLEIF EntityCategory, ETO providerType, judgment by a person, name rule, Wikidata P31). A type requires a basis.

**core:registrationStatus** (datatype property; subject: core:Identifier; object: xsd:string)  
The registration status reported by the issuing registry (ISSUED, LAPSED, RETIRED and the like). Lapsed registrations are common among sanctioned organizations, so currency is recorded separately from the value.

**core:source** (datatype property; object: xsd:string)  
Data source name; provenance tag.

**core:startYear** (datatype property; object: xsd:gYear)  
Start year of the relation (temporal vocabulary for supply, contracts and similar).

**core:tier** (datatype property; object: xsd:string)  
How official the source is. T1: official sources, that is governments, international organizations, public registers and disclosures required by law. T2: semi-official sources such as exchanges and industry associations. T3: analyses and data compiled by research institutes or other curators. T4: auxiliary sources such as automatically coded news events.

**core:validFrom** (datatype property; object: xsd:date)  
Start of valid time; used for temporal alignment of all nodes and edges.

**core:validTo** (datatype property; object: xsd:date)  
End of valid time.

**core:wikidataQID** (datatype property; subject: core:Entity; object: xsd:string)  
Wikidata QID; fallback identifier for organizations without an LEI, and canonical identifier for spatial nodes.

## intl

**intl:ControlledItem** (class; subclass of: core:Entity)  
Kind of item designated by an export control (material, equipment or technology). Identity criterion: the issuing control together with its designation wording. Connection to trade statistics is by approximation to HS commodity groups via intl:isApproximatedByHSCode.

**intl:CountryChartColumn** (class; subclass of: core:Entity)  
Column identifier of the Commerce Country Chart (15 CFR 738.3(c), header row of Supplement No. 1 to Part 738): CB1-3, NP1-2, NS1-2, MT1, RS1-2, FC1, CC1-3, AT1-2.

**intl:ECCN** (class; subclass of: intl:ControlledItem)  
Export Control Classification Number (15 CFR 738.2(d)(1)). The category of controlled items defined by one entry of the Commerce Control List (Supplement No. 1 to 15 CFR Part 774). canonicalId = eccn:<number>; intl:eccn is the unique key. The designation wording is the heading (intl:eccnHeading). Built only by rule from the official CCL. EAR99 is not a CCL entry and is therefore not an instance of this class.

**intl:ECCNParagraph** (class; subclass of: intl:ControlledItem)  
Paragraph of the List of Items Controlled (15 CFR 738.2(d)(2)(iv), e.g. 3A090.a). canonicalId = eccn:<number>.<paragraph>. The ECCN it belongs to is given by intl:isParagraphOf. Modeled as a node because Federal Register amendments and HS6 approximations arrive at paragraph level.

**intl:ExportControl** (class; subclass of: core:Policy)  
Export control measure (BIS rules, China dual-use rules, the 2019 Japanese export controls). Subject of restricts.

**intl:FinancialSanction** (class; subclass of: intl:Sanction)  
Financial sanction such as an asset or transaction freeze.

**intl:GeopoliticalEvent** (class; subclass of: core:Event)  
Geopolitical occurrence such as a conflict, tariff or policy shift. Subject of disrupts.

**intl:InvestmentRestriction** (class; subclass of: intl:Sanction)  
Restriction on equity investment or acquisition.

**intl:LicenseRequirement** (class; subclass of: intl:ExportControl)  
One license requirement of the control list, usually one row of the License Requirements table of an ECCN entry (15 CFR 738.2(d)(2)(ii)): one reason for control, a scope, and a Country Chart column or a destination statement. A row that covers some items without and others with a further condition is written as two requirements. A requirement that the regulation states outside the table, for example in a footnote of the Country Chart, is written in the same way. Rows identical across editions in ECCN, reason, scope and destination statement are merged. Points to exactly one ECCN through bridge:restricts.

**intl:ListingLicenseRequirement** (class; subclass of: intl:ExportControl)  
The license requirement that a listing imposes on transactions to which the listed organization or person is a party, as stated in the entry of the list, for example the License Requirement column of the BIS Entity List (Supplement No. 4 to Part 744 of the EAR). It applies whatever the destination and in addition to the license requirements of the control list (intl:LicenseRequirement), which follow from the item and the destination. Belongs to exactly one listing.

**intl:OwnershipAssertion** (class; subclass of: core:Entity)  
Reified equity ownership relation between an owner, which is an organization or a natural person, and an organization. The share, the period of validity and the source are asserted on this individual.

**intl:OwnershipPath** (class; subclass of: core:Entity)  
Ownership chain from a sanctioned entity through one to three ownership hops to a non-sanctioned legal person. Subject of circumvents (reification of a suspected circumvention path).

**intl:ReasonForControl** (class; subclass of: core:Entity)  
One code of the Reason(s) for Control (15 CFR 738.2(d)(2)(ii)): NS, MT, NP, CB, CC, CW, RS, SL, SS, UN, AT, FC, EI, SI. A reason without a code, such as foreign policy, is not an individual; it stays as intl:reasonLabel on the license requirement row.

**intl:Sanction** (class; subclass of: core:Policy)  
Sanction measure (financial, investment, technology transfer). Object of circumvents.

**intl:SanctionListing** (class; subclass of: core:Entity)  
The fact of being listed on a given sanctions register for a given period, carrying the listed organization or person, the underlying measure, the issuing authority, the period of effect and the source.

**intl:SanctionedEntity** (class; subclass of: core:Organization)  
Organization listed on a sanctions or control register (OFAC SDN, BIS Entity List, China UEL and similar). Subclass of core:Organization. A sanctioned entity that is also a supply chain actor (gvc:Company) is written as one resource with both types, or as two resources that are matched by their LEI. Listing is a revocable status, so this class is a derived classification for querying current listings; the listing fact itself is carried by intl:SanctionListing.

**intl:TechTransferBan** (class; subclass of: intl:Sanction)  
Prohibition on transferring technology or know-how.

**intl:TradeMeasure** (class; subclass of: core:Policy)  
Trade policy intervention (GTA records, WTO anti-dumping, countervailing duties, non-tariff measures).

**intl:appliesForReason** (object property; subject: intl:LicenseRequirement; object: intl:ReasonForControl)  
Reason for control of a license requirement row (at most one).

**intl:appliesToDestination** (object property; subject: intl:LicenseRequirement; object: core:Country)  
A country to which a license requirement row applies, resolved from the destination statement of the row (intl:destinationText), e.g. a named country, a Country Group or all destinations. A license is required for that country for the reason and scope of the row, unless a license exception applies. Recorded only when every destination of the statement has been resolved; a row with a destination statement and no recorded country is undecided, not license-free. Country Groups change between editions, so the edition used is recorded as for intl:requiresLicenseFor. Rows that name a Country Chart column use intl:usesCountryChartColumn instead, unless the regulation makes a special provision for some countries of that column and for the items of the row; the countries are then named here, those with the special provision in a requirement of their own.

**intl:appliesToParagraph** (object property; subject: intl:LicenseRequirement; object: intl:ECCNParagraph)  
An item that the requirement covers, together with everything below it, when it does not cover the whole entry. Items that the text excludes ("except") are never given here; the items that remain are listed instead.

**intl:bansTechTransferTo** (object property; subject: intl:TechTransferBan; object: core:Organization)  
Organization to which a technology transfer ban applies.

**intl:cclCategory** (datatype property; subject: intl:ECCN; object: xsd:string)  
First character of the ECCN (category 0-9).

**intl:cclGroup** (datatype property; subject: intl:ECCN; object: xsd:string)  
Second character of the ECCN (product group A-E).

**intl:columnId** (datatype property; subject: intl:CountryChartColumn; object: xsd:string)  
Country Chart column identifier (e.g. NS1).

**intl:controlScope** (datatype property; subject: intl:ExportControl; object: xsd:string)  
Scope of an export control (product families, countries and similar).

**intl:correspondenceBasis** (datatype property; object: xsd:string)  
Basis of an HS correspondence edge (intl:isApproximatedByHSCode): official_table (official EU dual-use CN correlation table, ECCN side) | description_candidate (candidate from comparing wording) | official_hs_list (the measure's announcement publishes the items together with an HS list, e.g. Japan 2019) | description_human_reviewed (a candidate from comparing the description with HS wording, confirmed by a person; ETO inputs and ECCNs).

**intl:correspondenceLevel** (datatype property; object: xsd:string)  
Level of the HS product targeted by an HS correspondence edge: HS6 (subheading) | HS4 (heading). HS4 is used when the HS6 is ambiguous but the heading is fixed (ETO inputs).

**intl:correspondenceNote** (datatype property; object: xsd:string)  
Explanatory note on the basis of an HS correspondence edge (a gloss of the coded correspondenceBasis).

**intl:correspondenceRelationship** (datatype property; object: xsd:string)  
Relationship type, taken from the UNSD correlation table, of an HS edition correspondence edge (core:correspondsToHSCode): 1:1 | 1:n | n:1 | n:n (left side HS2022, right side HS2017).

**intl:coveredItemScope** (datatype property; subject: intl:ListingLicenseRequirement; object: xsd:string)  
all_subject_items | ccl_items | other. all_subject_items: every item subject to the EAR. ccl_items: every item on the Commerce Control List, whatever is said about items outside it. other: the text sets a further condition (an end use, an exception, part of the list), so this record alone does not decide whether a license is required; the text is in intl:requirementText.

**intl:derivationBasis** (datatype property; subject: intl:ExportControl; object: xsd:string)  
Basis for creating bridge:restricts from a measure other than a license requirement row. The only value is official_hs_list (the measure's announcement publishes the designated items together with an HS list, as in Japan 2019). The HS approximation of such an item is recorded with intl:isApproximatedByHSCode (correspondenceBasis = official_hs_list).

**intl:designationWording** (datatype property; subject: intl:ControlledItem; object: xsd:string)  
The designation wording by which the issuing control document specifies the item; the second half of the identity criterion. Items whose source ships no wording leave it absent, reported at warning level by shape validation (documented exception).

**intl:destinationText** (datatype property; subject: intl:LicenseRequirement; object: xsd:string)  
Text of the Country chart cell of a license requirement row (destination statement).

**intl:eccn** (datatype property; subject: intl:ControlledItem; object: xsd:string)  
Export Control Classification Number (ECCN). A control classification distinct from HS, so it is a property of the designated item, not an identifier axis of the commodity group (core:Product).

**intl:eccnHeading** (datatype property; subject: intl:ECCN; object: xsd:string)  
Heading of the ECCN entry (latest edition).

**intl:endsAtOrganization** (object property; subject: intl:OwnershipPath; object: core:Organization)  
End of the ownership path (the non-sanctioned legal person).

**intl:eventDate** (datatype property; subject: intl:GeopoliticalEvent; object: xsd:date)  
Date of the geopolitical event.

**intl:financiallySanctions** (object property; subject: intl:FinancialSanction; object: core:Organization)  
A financial sanction targets the organization.

**intl:hasAcquired** (object property; subject: core:Organization; object: core:Organization)  
Acquisition or merger between firms.

**intl:hasJointVentureWith** (object property; subject: core:Organization; object: core:Organization)  
Joint venture relation between firms.

**intl:hasOwnedOrganization** (object property; subject: intl:OwnershipAssertion; object: core:Organization)  
The organization whose equity is held.

**intl:hasOwner** (object property; subject: intl:OwnershipAssertion; object: core:Organization or core:Person)  
The organization or natural person holding the equity share.

**intl:hasProductionFacility** (object property; subject: core:Organization; object: core:Location)  
Location of the organization's production facility.

**intl:hasStrategicAllianceWith** (object property; subject: core:Organization; object: core:Organization)  
Strategic alliance between firms.

**intl:hsVersion** (datatype property; object: xsd:string)  
HS edition in which an intl:isApproximatedByHSCode edge holds: HS2022 | HS2017. The edition of an edition-specific HS commodity node (core:Product) is also recorded with this property (one value per node). On an edge whose code is the same in both editions, both values are given. The edition of the correspondence table is recorded in core:source.

**intl:imposes** (object property; subject: core:Country; object: intl:TradeMeasure)  
The country imposes a trade measure.

**intl:imposesLicenseRequirement** (object property; subject: intl:SanctionListing; object: intl:ListingLicenseRequirement)  
The license requirement stated in the entry of the listing. Differs from intl:isBasedOnMeasure, which gives the measure under which the organization or person was listed. A listing without this property has no recorded requirement; it is not license-free.

**intl:isApproximatedByHSCode** (object property; subject: intl:ControlledItem; object: core:Product)  
The HS commodity group by which a controlled item is approximated in trade statistics. One item may be approximated by several groups, and a group is a broader aggregation unit than the designation wording.

**intl:isBasedOnMeasure** (object property; subject: intl:SanctionListing; object: intl:Sanction or intl:ExportControl)  
The measure underlying the listing (a financial sanction or an export control).

**intl:isColumnOfReason** (object property; subject: intl:CountryChartColumn; object: intl:ReasonForControl)  
Reason for control to which a Country Chart column belongs (exactly one, e.g. NS1 -> NS).

**intl:isControlledForReason** (object property; subject: intl:ECCN; object: intl:ReasonForControl)  
Derived relation: ?lr bridge:restricts ?eccn ; intl:appliesForReason ?r => ?eccn intl:isControlledForReason ?r. Created by rule from license requirement rows. The scope and the exceptions of the row are not carried over.

**intl:isControlledUnderColumn** (object property; subject: intl:ECCN; object: intl:CountryChartColumn)  
Derived relation: ?lr bridge:restricts ?eccn ; intl:usesCountryChartColumn ?c => ?eccn intl:isControlledUnderColumn ?c. The scope and the exceptions of the row are not carried over, so whether a license is required is read from the license requirement rows, not from this relation.

**intl:isEnactedBy** (object property; subject: core:Policy; object: core:Country)  
Country that enacted the policy.

**intl:isExportControlledBy** (object property; subject: core:Product; object: intl:ExportControl)  
The commodity group falls within the approximated scope of a control (an HS-level aggregate statement). The direct object at designation level is expressed by ControlledItem and restricts.

**intl:isHeadquarteredIn** (object property; subject: core:Organization; object: core:Country)  
Country of the organization's headquarters. The evidence is a source that states the headquarters address (GLEIF headquartersAddress, the head-office address in a filing). Sanctions-list addresses do not say whether they are headquarters, so they are not expressed with this relation. The ETO provider country (headquarters of the ultimate parent) is not expressed with this relation either.

**intl:isIncorporatedIn** (object property; subject: core:Organization; object: core:Country)  
Country of incorporation of the organization. The evidence is the jurisdiction of formation (GLEIF entity.jurisdiction) first, with the country of the legal address (GLEIF legalAddress) kept as secondary evidence.

**intl:isIssuedBy** (object property; subject: intl:SanctionListing or intl:Sanction; object: core:Organization)  
The authority that issued the listing, or the jurisdiction of the register. The subject may also be a whole list (intl:Sanction); the relation then gives the authority that issued the list (for example OFAC or BIS).

**intl:isOwnedBy** (object property; subject: core:Organization; object: core:Organization or core:Person)  
Inverse of the ownership relation.

**intl:isParagraphOf** (object property; subject: intl:ECCNParagraph; object: intl:ECCN)  
The ECCN entry to which the paragraph belongs.

**intl:isRestrictedBy** (object property; subject: intl:ControlledItem; object: intl:ExportControl)  
Explicit link from a designated item to the export control restricting it. Inverse of bridge:restricts, emitted at materialization so that shape validation can count it under the open-world assumption.

**intl:isSubparagraphOf** (object property; subject: intl:ECCNParagraph; object: intl:ECCNParagraph)  
The paragraph immediately above this paragraph in the List of Items Controlled (e.g. 3B001.c.1 for 3B001.c.1.a). Follow the property repeatedly to reach all enclosing paragraphs.

**intl:isSubsidiaryOf** (object property; subject: core:Organization; object: core:Organization)  
Subsidiary relation, from GLEIF Level-2 and ICIJ ownership structures. Transitive, but the transitivity is that of control and not of equity share: aggregate shareholding is computed separately from the share carried on the ownership assertion. An organization cannot be its own subsidiary; this constraint is checked by a SHACL cycle shape, because OWL 2 DL does not allow a transitive property to be declared irreflexive.

**intl:itemsInHeading** (datatype property; subject: intl:ECCN; object: xsd:boolean)  
Whether the published text notes that the list of items is in the heading.

**intl:listsEntity** (object property; subject: intl:Sanction; object: intl:SanctionedEntity or core:Person)  
The sanction measure lists a sanctioned entity (organization) or a person. Organizations are typed intl:SanctionedEntity and natural persons core:Person; the two are disjoint.

**intl:listsOrganization** (object property; subject: intl:SanctionListing; object: core:Organization)  
The organization the listing refers to. A listing of a natural person uses intl:listsPerson; a listing has one or the other.

**intl:listsPerson** (object property; subject: intl:SanctionListing; object: core:Person)  
The natural person the listing refers to. A listing of an organization uses intl:listsOrganization; a listing has one or the other.

**intl:ownershipPct** (datatype property; subject: intl:OwnershipAssertion; object: xsd:decimal)  
Ownership share in percent. An attribute of the ownership assertion individual, not of an organization.

**intl:owns** (object property; subject: core:Organization or core:Person; object: core:Organization)  
Equity ownership. The base edge on which ownership paths, and hence circumvention, are traced. Irreflexive: a legal person does not own itself.

**intl:paragraphId** (datatype property; subject: intl:ECCNParagraph; object: xsd:string)  
Paragraph number without the entry number and without the leading period (e.g. a, b.2 for 3A001.b.2).

**intl:paragraphText** (datatype property; subject: intl:ECCNParagraph; object: xsd:string)  
Paragraph wording (first 240 characters).

**intl:reasonCode** (datatype property; subject: intl:ReasonForControl; object: xsd:string)  
Reason for control code (e.g. NS).

**intl:reasonLabel** (datatype property; subject: intl:LicenseRequirement; object: xsd:string)  
Wording of a reason for control that has no code, as published (e.g. foreign policy).

**intl:relatedControls** (datatype property; subject: intl:ECCN; object: xsd:string)  
Related Controls text as published. References between ECCNs are kept only in this property and are not amendment relations.

**intl:requirementText** (datatype property; subject: intl:ListingLicenseRequirement; object: xsd:string)  
Text of the license requirement in the entry of the list, as published.

**intl:requiresLicenseFor** (object property; subject: intl:CountryChartColumn; object: core:Country)  
An X in a cell of the Commerce Country Chart (a license is required for that country for the reason of that column). Checked per edition of Supplement No. 1 to Part 738; the edition used is given in core:source. It is not the start of valid time (core:validFrom). The absence of this relation does not always mean that no license is required: the chart refers some destinations to other sections, in the row of the country (Cuba, Iran, North Korea and Syria) or in a footnote (Russia and Belarus, for example).

**intl:reserved** (datatype property; subject: intl:ECCNParagraph; object: xsd:boolean)  
Whether the paragraph is [Reserved].

**intl:restrictsInvestmentIn** (object property; subject: intl:InvestmentRestriction; object: core:Organization)  
Organization to which an investment restriction applies.

**intl:sanctionDate** (datatype property; subject: intl:Sanction; object: xsd:date)  
Effective date of the sanction (approximation basis for valid time).

**intl:scopeText** (datatype property; subject: intl:LicenseRequirement; object: xsd:string)  
Text of the Control(s) cell of a license requirement row (e.g. 3A090.a). Used instead of intl:controlScope.

**intl:scopeType** (datatype property; subject: intl:LicenseRequirement; object: xsd:string)  
What the requirement covers: entire_entry | sub_items | technology_or_software_for | other. entire_entry: every item of the entry, without exception. sub_items: the items given with intl:appliesToParagraph and everything below them; also used when the text makes an exception, with the items that remain. technology_or_software_for: technology or software for other items. other: the text sets a further condition, so this record alone does not decide whether a license is required; the text is in intl:scopeText. Every license requirement has one of these values.

**intl:startsAtEntity** (object property; subject: intl:OwnershipPath; object: intl:SanctionedEntity)  
Start of the ownership path (the sanctioned entity).

**intl:usesCountryChartColumn** (object property; subject: intl:LicenseRequirement; object: intl:CountryChartColumn)  
Country Chart columns referenced by a license requirement row (0..n). Where there is none, a destination statement is present. When the regulation makes a special provision for some countries of a column and for the items of the requirement (RS 1 of 0A919, for example), the column is not given and the countries are named with intl:appliesToDestination.

## gvc

**gvc:Company** (class; subclass of: core:Organization)  
Firm as a supply chain actor. Subclass of core:Organization. A firm that is also a sanctioned entity (intl:SanctionedEntity) is written as one resource with both types, or as two resources that are matched by their LEI.

**gvc:Dependency** (class; subclass of: core:Entity)  
Reified dependency of an actor on a product or supplier (single-sourcing, high concentration), carrying an HHI value. Subject of exposes.

**gvc:Input** (class; subclass of: core:Product)  
Process input in the sense of the ETO Supply Chain Explorer (materials and process inputs).

**gvc:PriceIndex** (class; subclass of: core:Entity)  
Price index time series for memory products (for example the ECOS DRAM export price index).

**gvc:RiskNode** (class; subclass of: core:Entity)  
Exposure target where geopolitical and concentration risk combine (firm, product, route or region). Object of exposes.

**gvc:SupplyEdge** (class; subclass of: core:Entity)  
Reified supply relation from one party to another, carrying direction, time and confidence. Transaction values are not assigned for lack of disclosure; only direction and existence. Object of affects. Supplier and customer are core:Organization or core:Person.

**gvc:TradeFlow** (class; subclass of: core:Entity)  
Reified country-to-country trade flow per product (HS code, value, quantity), built from UN Comtrade and BACI. Object of disrupts.

**gvc:UnattributedProviderGroup** (class; subclass of: core:Entity)  
The 'Various companies', 'Various countries' and 2022-edition 'Various' rows of the ETO provider table. They pool several companies or countries, so the supply cannot be attributed to one. Disjoint with gvc:Company and core:Country so that they are never counted as a company or a country.

**gvc:dependsOnProduct** (object property; subject: gvc:Dependency; object: core:Product)  
Product depended upon.

**gvc:dependsOnSupplier** (object property; subject: gvc:Dependency; object: core:Organization)  
Supplier organization depended upon.

**gvc:directlySupplies** (object property; subject: core:Organization; object: core:Organization)  
Direct supply (first-tier trade).

**gvc:disclosureResolution** (datatype property; object: xsd:string)  
How detailed the disclosures behind the record are. Disclosure rules differ by country, so records from different countries are not equally detailed.

**gvc:hasCustomer** (object property; subject: gvc:SupplyEdge; object: core:Organization or core:Person)  
Customer side of a supply relation, an organization or a natural person.

**gvc:hasDependentActor** (object property; subject: gvc:Dependency; object: core:Entity)  
Actor that depends (firm or country).

**gvc:hasSuppliedProduct** (object property; subject: gvc:SupplyEdge; object: core:Product)  
Product of the supply relation.

**gvc:hasSupplier** (object property; subject: gvc:SupplyEdge; object: core:Organization or core:Person)  
Supplier side of a supply relation, an organization or a natural person.

**gvc:hasSupplyDestination** (object property; subject: gvc:SupplyEdge; object: core:Country)  
Country to which the supplied goods finally go. It can differ from the country of the customer, for example when the customer passes the goods on. A supply relation states one destination; goods that go to two countries are written as two supply relations.

**gvc:hhi** (datatype property; object: xsd:decimal)  
Herfindahl-Hirschman index (0 to 1; sum of squared shares). Concentration of dependency or risk.

**gvc:indexValue** (datatype property; subject: gvc:PriceIndex; object: xsd:decimal)  
Value of the price index.

**gvc:indirectlySupplies** (object property; subject: core:Organization; object: core:Organization)  
Indirect supply (second tier or beyond, or via intermediaries).

**gvc:isDestinedForCountry** (object property; subject: gvc:TradeFlow; object: core:Country)  
Importing (destination) country of the trade flow.

**gvc:isPriceIndexOf** (object property; subject: gvc:PriceIndex; object: core:Product)  
Product the price index refers to.

**gvc:marketShare** (datatype property; object: xsd:decimal)  
Market share in percent (0 to 100), for example ETO share_provided. A share belongs to one product, so it is given on the statement (rdf:Statement) that the firm produces the product, not on the firm alone.

**gvc:oemSupplies** (object property; subject: core:Organization; object: core:Organization)  
OEM supply (original equipment manufacturing).

**gvc:originatesFromCountry** (object property; subject: gvc:TradeFlow; object: core:Country)  
Exporting (origin) country of the trade flow.

**gvc:producesProduct** (object property; subject: gvc:Company; object: core:Product)  
Product the firm produces.

**gvc:providesInput** (object property; subject: gvc:Company or core:Country or gvc:UnattributedProviderGroup; object: core:Product)  
A firm or a country provides a specific input or equipment (ETO PROVIDES, with a share percentage). ETO providers include both firms and countries (a country row is the combined share of that country's firms). Edges carry providerType (organization | country).

**gvc:supplies** (object property; subject: core:Organization; object: core:Organization)  
Organization-to-organization supply (the superproperty of the supply family); named counterparties from DART business reports. Endpoints are core:Organization, including universities, research institutes and government bodies besides firms. For firm-only analysis, filter endpoints whose core:organizationType is Corporation.

**gvc:suppliesViaReroute** (object property; subject: core:Organization; object: core:Organization)  
Rerouted supply (via third countries or intermediaries); a circumvention screening signal.

**gvc:tradeQuantity** (datatype property; subject: gvc:TradeFlow; object: xsd:decimal)  
Quantity of the trade flow.

**gvc:tradeValueUSD** (datatype property; subject: gvc:TradeFlow; object: xsd:decimal)  
Value of the trade flow in USD.

**gvc:tradesProduct** (object property; subject: gvc:TradeFlow; object: core:Product)  
Product (HS) of the trade flow.

## bridge

**bridge:affects** (object property; subject: intl:SanctionedEntity; object: gvc:Company or gvc:SupplyEdge)  
A sanctioned entity affects a supply chain actor or supply relation (at-risk marking). Rule of thumb: if a sanctioned entity is an endpoint of a supply relation, that relation is at risk.

**bridge:bridgeRelation** (object property)  
Common superproperty of the cross-domain relations between the international relations and supply chain domains.

**bridge:circumvents** (object property; subject: intl:OwnershipPath; object: intl:Sanction)  
An ownership path circumvents a sanction (suspicion). Rule of thumb: a sanctioned entity owning, within one to three hops, a non-sanctioned supplier of the target raises circumvention suspicion.

**bridge:disrupts** (object property; subject: intl:GeopoliticalEvent; object: gvc:TradeFlow)  
A geopolitical event disrupts a trade flow. Rule of thumb: overlap between event countries and trading countries yields impact candidates, with a lag.

**bridge:exposes** (object property; subject: gvc:Dependency; object: gvc:RiskNode)  
A dependency exposes a risk node. Rule of thumb: single-source dependency combined with geopolitical risk implies risk exposure.

**bridge:geoRisk** (datatype property; object: xsd:decimal)  
Geopolitical risk attribute of exposes (for example a value of the Geopolitical Risk index).

**bridge:hasSuppliedControlledItem** (object property; subject: gvc:SupplyEdge; object: intl:ControlledItem)  
The controlled item (ECCN or ECCN paragraph) under which the goods of the supply relation have been classified. Parallel to gvc:hasSuppliedProduct, which gives their HS commodity group. Recorded only when all goods of the relation have been classified; without it, the controlled items reached through intl:isApproximatedByHSCode are candidates only. A partial correspondence is not a classification.

**bridge:hops** (datatype property; object: xsd:integer)  
Number of ownership hops on the circumvention path (1 to 3).

**bridge:lag** (datatype property; object: xsd:integer)  
Lag of disrupts in months: measure at t, trade effect at t plus lag.

**bridge:magnitude** (datatype property; object: xsd:decimal)  
Magnitude attribute of disrupts (observed relative change).

**bridge:restricts** (object property; subject: intl:ExportControl; object: intl:ControlledItem)  
An export control restricts a designated item. Decision rule: an item is controlled when the control's designation wording specifies it; the link to trade statistics follows intl:isApproximatedByHSCode. There are only two creation paths. (1) Rule-based parsing of the official CCL: intl:LicenseRequirement -> intl:ECCN (one license requirement row points to one ECCN). (2) A measure with an official HS list (intl:derivationBasis = official_hs_list, e.g. Japan 2019) -> the items its announcement designates. Carrying a control over to HS6 trade data is a path through intl:isApproximatedByHSCode, not a restricts edge.

**bridge:riskScore** (datatype property; object: xsd:decimal)  
Risk score attribute of affects (0 to 1).

**bridge:scope** (datatype property; object: xsd:string)  
Scope attribute of restricts (licensing scope).

**bridge:suspicion** (datatype property; object: xsd:decimal)  
Circumvention suspicion attribute (0 to 1).
