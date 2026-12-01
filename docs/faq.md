# FAQ

???+ question "Why does a successful command return portal_required?"

    The lookup completed, but the resolver could not confirm an eligible
    tracking link. Read the `reason` field to tell a broad, ambiguous, or
    unmatched search apart. [Portal results](./troubleshooting.md#portal-results)

??? question "Do I have to pass a link ID?"

    A destination and Website ID are enough to start a search. A known link
    or advertiser ID narrows the search and helps if the broad search reaches
    its eight-page limit.

??? question "Does the resolver follow the tracking URL?"

    The resolver contacts only the CJ Link Search endpoint. It returns
    tracking URLs as data for use in a sponsored article anchor. The tool
    leaves publishing and CJ account settings to the publisher.

??? question "Why did a link for the same merchant get rejected?"

    The tracking link must belong to your promotional property and point to
    the exact destination or allow a permitted deep link on the same host.
    Some product-bound links carry query parameters that make them
    ineligible for rewriting.
