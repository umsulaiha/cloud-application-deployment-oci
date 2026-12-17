import io, json, csv
import oci

def handler(ctx, data):
    event=json.loads(data.getvalue())
    bucket=event['data']['additionalDetails']['bucketName']
    name=event['data']['resourceName']
    signer=oci.auth.signers.get_resource_principals_signer()
    client=oci.object_storage.ObjectStorageClient(config={}, signer=signer)
    ns=client.get_namespace().data
    obj=client.get_object(ns, bucket, name)
    rows=list(csv.DictReader(io.StringIO(obj.data.text)))
    clean=[]; errors=[]
    for r in rows:
        try:
            r['name']=r['name'].strip().title(); r['amount']=float(r['amount'])
            r['status']='VALID' if r['amount']>0 else 'INVALID'; clean.append(r)
        except Exception as e:
            errors.append({'row':r,'error':str(e)})
    out={'file':name,'total_rows':len(rows),'valid':len(clean),'errors':len(errors),'total_amount':sum(x['amount'] for x in clean),'records':clean}
    client.put_object(ns,'app-processed','processed_'+name.replace('.csv','.json'),json.dumps(out,indent=2))
    return {'status':'processed','file':name,'valid':len(clean),'errors':len(errors)}
