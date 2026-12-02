"""Round-trip TriG with RDFLib and check nanopublication graph linkage."""
import argparse
import json
from pathlib import Path


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    a=p.parse_args()
    try:
        from rdflib import Dataset,Namespace,RDF
    except ImportError:
        p.exit(2,"RDFLib is unavailable; record TriG verification as pending.\n")
    np=Namespace("http://www.nanopub.org/nschema#")
    prov=Namespace("http://www.w3.org/ns/prov#")
    data=Dataset()
    data.parse(a.file,format="trig")
    errors=[]
    count=0
    for graph in data.graphs() if hasattr(data,"graphs") else data.contexts():
        for pub in graph.subjects(RDF.type,np.Nanopublication):
            count+=1
            names=[]
            for relation in (np.hasAssertion,np.hasProvenance,np.hasPublicationInfo):
                choices=list(graph.objects(pub,relation))
                if len(choices)!=1 or not len(data.graph(choices[0])):
                    errors.append(f"{pub}: inspect {relation}")
                else:
                    names.append(choices[0])
            if len(names)==3:
                assertion,provenance,info=names
                if len(set([graph.identifier,*names]))!=4: errors.append(f"{pub}: overlapping graphs")
                if not list(data.graph(provenance).objects(assertion,prov.wasDerivedFrom)): errors.append(f"{pub}: missing evidence link")
                if not list(data.graph(info).predicate_objects(pub)): errors.append(f"{pub}: missing publication information")
    if not count: errors.append("no nanopublication head")
    print(json.dumps({"nanopublications":count,"review":errors}))
    raise SystemExit(int(bool(errors)))
